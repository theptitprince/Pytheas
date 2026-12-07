// ETDEL © 2026 — vagues de la mer du vent (0.15.1) : déplacement de la surface, pentes, jacobien, abri, coques, fonds
// Partagé par la mer (vue3d/mer.gdshader) et l'écume posée dessus (vue3d/ecume.gdshader) : l'écume des sillages et du
// ressac suit les mêmes vagues. État de la mer : vue3d/etat_mer.gd (vent publié → Hs, Tp, direction, trains, cascades).
// Deux rendus de la même mer :
// - mer_fft : océan de Tessendorf calculé sur la carte graphique par l'extension libre
//   phileas/addons/godot_ocean_waves (Ethan Truong, licence MIT) : cartes de déplacement (x, hauteur, z) et de pentes
//   (pente x, pente z, ∂Dx/∂x, écume accumulée) par cascade, tuiles de 500, 100 et 25 m (diviseurs de 1 000 m) ;
// - sinon : somme de vagues de Gerstner (Gerstner 1802 ; Finch 2004, GPU Gems chap. 1) tirées du même spectre,
//   vecteurs d'onde multiples de 2π/1 000 m.
// Atténuations de la hauteur (choix de rendu, affichage seul) :
// - abri local : fetch remonté dans le vent sur 3 km (masque des terres publiées, trois rayons), hauteur limitée par
//   le fetch (JONSWAP, Shore Protection Manual 1984) g·Hs/U² = 1,6·10⁻³·√(g·F/U²) rapportée à la mer du navire
//   (déjà limitée par le fetch effectif au navire, vue3d/etat_mer.gd) ; un bassin abrité reste calme ;
// - petits fonds : hauteur au plus 0,55·profondeur (déferlement par la profondeur, critère de McCowan H/d ≈ 0,78 sur
//   les plus hautes vagues ; ESTIME) ;
// - coques : rien à l'intérieur de la coque des navires (forme de gélule L × B), retour progressif sur une marge
//   (la flottaison des navires reste juste : pas de mouvements des navires avant J13).

uniform float temps = 0.0;                    // s
uniform vec2 decalage = vec2(0.0);            // (e, −n) du navire joué modulo 1 000 m
uniform vec2 position_navire = vec2(0.0);     // (e, n) absolus du navire joué (m)
uniform bool mer_fft = false;
// Gerstner : (kx, kz) dans le plan de la scène (rad/m), amplitude (m), raideur Q.
uniform vec4 trains[12];
uniform int nombre_trains = 0;
// FFT : cartes de l'extension, et par cascade (1/tuile, échelle des déplacements, échelle des pentes, portée (m) des
// déplacements de la cascade).
uniform sampler2DArray deplacements_fft : filter_linear, repeat_enable;
uniform sampler2DArray pentes_fft : filter_linear, repeat_enable;
uniform vec4 echelles_fft[3];
uniform int cascades_fft = 0;
// Abri : masque des terres de la zone (1 : terre), origine (e, n) et taille (m) ; sens (e, n) d'où vient le vent ;
// vent (m/s) et hauteur significative de la mer au navire joué (m).
uniform sampler2D masque_terre : filter_linear, repeat_disable;
uniform vec2 origine_masque = vec2(0.0);
uniform vec2 taille_masque = vec2(1.0);
uniform float avec_masque = 0.0;
uniform vec2 amont = vec2(0.0, 1.0);
uniform float vent_mer = 0.0;
uniform float hs_large = 0.0;
// Profondeurs (m, positives vers le bas) de la grille de la bathymétrie publiée.
uniform sampler2D profondeurs : filter_linear, repeat_disable;
uniform vec2 origine_fonds = vec2(0.0);
uniform vec2 taille_fonds = vec2(1.0);
uniform float avec_fonds = 0.0;
// 0.29.0 : cote = valeur lue · x + y ; (1, 0) pour la grille publiée ; mer d'un monde (avec_masque = 2) : codes des
// pièces de carte/mer/ (vue3d/abri.gd), x = 255·pas_cote, y = cote_origine − pas_cote ; ils font aussi le masque.
uniform vec2 codes_fonds = vec2(1.0, 0.0);
// 0.22.0 : marée au navire suivi (m au-dessus du ZH) : hauteur d'eau = cote + marée.
uniform float maree_fonds = 0.0;
// Coques : (x, z) du centre dans la scène, (cos, sin) du cap grille ; (demi-longueur, demi-largeur, marge).
uniform vec4 coques[9];
uniform vec4 dims_coques[9];
uniform int nombre_coques = 0;

const float PHASES_TRAINS[12] = float[](0.0, 2.1, 4.4, 1.3, 5.6, 3.2, 0.7, 2.8, 5.1, 3.9, 1.9, 4.8);

float profondeur_fonds(vec2 pa) {
	if (avec_fonds < 0.5) {
		return 1000.0;
	}
	vec2 uv = (pa - origine_fonds) / taille_fonds;
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		return 1000.0;
	}
	return texture(profondeurs, uv).r * codes_fonds.x + codes_fonds.y + maree_fonds;
}

float terre_en(vec2 pa) {
	if (avec_masque > 1.5) {
		// Mer d'un monde : terre (code 0) ou maille découverte à la marée du moment.
		vec2 uv = (pa - origine_fonds) / taille_fonds;
		if (uv.x < 0.0 || uv.x >= 1.0 || uv.y < 0.0 || uv.y >= 1.0) {
			return 0.0;
		}
		float r = texelFetch(profondeurs, ivec2(uv * vec2(textureSize(profondeurs, 0))), 0).r;
		return (r < 0.5 / 255.0 || r * codes_fonds.x + codes_fonds.y + maree_fonds <= 0.0) ? 1.0 : 0.0;
	}
	vec2 uv = (pa - origine_masque) / taille_masque;
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		return 0.0;
	}
	return textureLod(masque_terre, uv, 0.0).r;
}

// Facteur de hauteur de l'abri local (bassins, jetées, côtes proches) en un point (e, n) : 1 en mer ouverte.
// Fetch local : trois rayons (−30°, 0, +30°, pondérés par cos²) remontant le vent sur PORTEE_ABRI m ; un rayon qui ne
// touche pas terre compte comme la haute mer (500 km). Hauteur de ce fetch rapportée à celle de la mer au navire.
const float PORTEE_ABRI = 3000.0;
float facteur_abri(vec2 pa) {
	if (avec_masque < 0.5 || hs_large < 0.01 || vent_mer < 0.5) {
		return 1.0;
	}
	float somme = 0.0;
	for (int r = -1; r <= 1; r++) {
		float ecart = float(r) * 0.5236;
		vec2 sens = vec2(amont.x * cos(ecart) + amont.y * sin(ecart), -amont.x * sin(ecart) + amont.y * cos(ecart));
		float fetch = 500000.0;
		for (int i = 1; i <= 16; i++) {
			float d = float(i) * (PORTEE_ABRI / 16.0);
			if (terre_en(pa + sens * d) > 0.5) {
				fetch = d;
				break;
			}
		}
		somme += (r == 0 ? 1.0 : 0.75) * fetch;
	}
	float fetch_local = somme / 2.5;
	float hs_fetch = 1.6e-3 * vent_mer * sqrt(fetch_local / 9.81);
	return clamp(hs_fetch / hs_large, 0.0, 1.0);
}

// Facteur des coques en un point de la scène (x, z) : 0 dans la coque, 1 au-delà de la marge.
float facteur_coques(vec2 q) {
	float f = 1.0;
	for (int i = 0; i < 9; i++) {
		if (i >= nombre_coques) {
			break;
		}
		vec2 d = q - coques[i].xy;
		vec2 avant = vec2(coques[i].w, -coques[i].z);      // (sin ψ, −cos ψ)
		vec2 tribord = vec2(coques[i].z, coques[i].w);      // (cos ψ, sin ψ)
		float le_long = dot(d, avant);
		float travers = dot(d, tribord);
		float demi_l = dims_coques[i].x;
		float demi_b = dims_coques[i].y;
		float segment = max(demi_l - demi_b, 0.0);
		float dist = length(vec2(max(abs(le_long) - segment, 0.0), travers)) - demi_b;
		f = min(f, smoothstep(0.0, dims_coques[i].z, dist));
	}
	return f;
}

// Facteur de hauteur des vagues en un point : abri × fonds × coques.
float facteur_vagues(vec2 pa, vec2 q, float hs) {
	float fonds = clamp(0.55 * profondeur_fonds(pa) / max(hs, 1e-3), 0.0, 1.0);
	return facteur_abri(pa) * fonds * facteur_coques(q);
}

// Déplacement (x, hauteur, z) de la surface au point de repos p (périodique), à la distance `loin` (m) de l'œil.
vec3 deplacement_vagues(vec2 p, float loin) {
	vec3 d = vec3(0.0);
	if (mer_fft) {
		for (int i = 0; i < 3; i++) {
			if (i >= cascades_fft) {
				break;
			}
			vec4 e = echelles_fft[i];
			float portee = e.w;
			float garde = 1.0 - smoothstep(portee * 0.5, portee, loin);
			if (garde > 0.0) {
				d += textureLod(deplacements_fft, vec3(p * e.x, float(i)), 0.0).xyz * e.y * garde;
			}
		}
	} else {
		for (int i = 0; i < 12; i++) {
			if (i >= nombre_trains) {
				break;
			}
			vec4 t = trains[i];
			float k = length(t.xy);
			float longueur = 6.283185 / k;
			// Le maillage s'espace au loin (≈ 4 % de la distance) : le train s'efface sous six mailles.
			float garde = clamp(longueur / (0.25 * max(loin, 1.0)) - 1.0, 0.0, 1.0);
			float phase = dot(t.xy, p) - sqrt(9.81 * k) * temps + PHASES_TRAINS[i];
			float s = sin(phase);
			d.y += t.z * cos(phase) * garde;
			d.xz -= t.w * t.z * (t.xy / k) * s * garde;
		}
	}
	return d;
}

// Pentes et jacobien au point de repos p : (∂h/∂x, ∂h/∂z, jacobien, écume accumulée FFT ou, avec les vagues de
// Gerstner, hauteur au pixel) ; `empreinte` : taille du pixel (m) pour effacer les vagues trop courtes. La hauteur au
// pixel garde les trains que le maillage efface au loin (deplacement_vagues) : elle place les moutons du niveau
// compatibilité sur les crêtes (mer.gdshader).
vec4 pentes_vagues(vec2 p, float empreinte) {
	vec2 g = vec2(0.0);
	float dxx = 0.0;
	float dzz = 0.0;
	float dxz = 0.0;
	float ecume = 0.0;
	if (mer_fft) {
		for (int i = 0; i < 3; i++) {
			if (i >= cascades_fft) {
				break;
			}
			vec4 e = echelles_fft[i];
			// Texel de la carte (m) : la cascade s'efface quand il devient plus petit que le pixel.
			float texel = 1.0 / (e.x * float(textureSize(pentes_fft, 0).x));
			float garde = clamp(2.0 * texel / max(empreinte, 1e-4), 0.0, 1.0);
			garde = mix(0.35, 1.0, garde);
			vec4 c = texture(pentes_fft, vec3(p * e.x, float(i)));
			g += c.xy * e.z * garde;
			dxx += c.z * e.z;
			ecume = max(ecume, c.w);
		}
		dzz = dxx;
	} else {
		for (int i = 0; i < 12; i++) {
			if (i >= nombre_trains) {
				break;
			}
			vec4 t = trains[i];
			float k = length(t.xy);
			float longueur = 6.283185 / k;
			float garde = clamp(1.0 - 4.0 * empreinte / longueur, 0.0, 1.0);
			float phase = dot(t.xy, p) - sqrt(9.81 * k) * temps + PHASES_TRAINS[i];
			float s = sin(phase) * garde;
			float c = cos(phase) * garde;
			ecume += t.z * c;
			vec2 u = t.xy / k;
			g -= t.z * t.xy * s;
			dxx -= t.w * t.z * u.x * t.x * c;
			dzz -= t.w * t.z * u.y * t.y * c;
			dxz -= t.w * t.z * u.x * t.y * c;
		}
		g /= 1.0 + abs(vec2(dxx, dzz));
	}
	float jacobien = (1.0 + dxx) * (1.0 + dzz) - dxz * dxz;
	return vec4(g, jacobien, ecume);
}
