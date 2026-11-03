// ETDEL © 2026 — mer de la vue 3D (J8, 0.15.1) : mer du vent d'après le vent publié, moutons, traînées d'écume, reflets
// Surface abaissée par la courbure de la Terre (courbure.gdshaderinc). 0.15.1 (remarque d'ETDEL : « des vagues s'il y a
// du vent ? ») : la surface est déplacée par les vagues de la mer du vent (vue3d/vagues.gdshaderinc : océan FFT de
// l'extension libre godot_ocean_waves aux niveaux standard et élevé, vagues de Gerstner du même spectre au niveau
// compatibilité ; état de la mer : vue3d/etat_mer.gd, d'après le vent vrai publié) ; rien dans la coque des navires
// (flottaison juste, pas de mouvements des navires avant J13), bassins abrités et petits fonds calmes.
// Les motifs sont périodiques de 1 000 m ; le poste passe la position du navire modulo 1 000 m (double précision) : la
// mer ne glisse pas avec le navire et la simple précision ne la fait pas trembler.
// Détail fin (rides et clapot) : trains sinusoïdaux courts (Finch 2004) et bruit de valeur, d'autant plus marqués
// que le vent est fort ; par calme, mer d'huile (miroir du ciel).
// Écume (choix de rendu, ESTIME, réglés sur les captures) :
// - moutons : crêtes des vagues raides (jacobien de la surface sous un seuil : Tessendorf 2001 ; écume accumulée de
//   l'océan FFT), découpés par un bruit et dosés par la fraction couverte de Monahan et O'Muircheartaigh (1980) ;
//   au niveau compatibilité (vagues de Gerstner), moutons épars sur les sommets des vagues, par groupes, coupés en
//   taches de quelques mètres (moutons_gerstner, 0.15.1) ;
// - traînées d'écume dans le lit du vent à partir de la force 7 (échelle de Beaufort) : bruit étiré le long du vent
//   (filets plus minces au niveau compatibilité : trainees_gerstner).
// Reflets : modèle d'éclairage de Godot (carte de rayonnement du ciel, Fresnel de Schlick, F0 ≈ 0,02 : SPECULAR =
// 0,25) ; la mer prend la couleur du ciel (grise et sombre sous un ciel couvert, bleue par beau temps) ; rugosité
// croissante avec le vent et au loin. Niveau élevé : reflets à l'écran (SSR) en plus.
// Petits fonds : teinte de l'eau selon la profondeur publiée (grille de 300 m) : turquoise sous 15 m, sable sous 3 m.
shader_type spatial;
render_mode world_vertex_coords, cull_back;

#include "res://poste/vue3d/courbure.gdshaderinc"
#include "res://poste/vue3d/bruit.gdshaderinc"
#include "res://poste/vue3d/vagues.gdshaderinc"

uniform vec4 couleur_profonde : source_color = vec4(0.02, 0.07, 0.1, 1.0);
uniform vec4 couleur_peu_profonde : source_color = vec4(0.04, 0.2, 0.2, 1.0);
uniform vec4 couleur_sable : source_color = vec4(0.25, 0.27, 0.2, 1.0);
uniform vec4 couleur_ecume : source_color = vec4(0.9, 0.93, 0.95, 1.0);
uniform int nombre_rides = 8;       // trains de rides (niveau de rendu)
uniform int octaves_clapot = 2;     // octaves du clapot irrégulier (bruit), niveau de rendu
uniform float rides = 1.0;          // force des rides et du clapot (0 : mer d'huile)
uniform float hs = 0.0;             // m, hauteur significative de la mer établie
uniform float longueur_pic = 10.0;  // m
uniform float moutons = 0.0;        // fraction de la surface couverte (Monahan)
uniform float trainees = 0.0;       // 0 à 1, traînées d'écume (force 7 et plus)
uniform vec2 sens_vent = vec2(1.0, 0.0);   // où va le vent, plan de la scène (X, Z)
uniform float rugosite_vent = 0.0;  // rugosité ajoutée par le vent
// Détail du clapot : carte de normales d'un bruit fractal périodique (NoiseTexture2D de Godot), deux échelles (25 et
// 8 m, diviseurs de 1 000 m) qui dérivent avec le vent (choix de rendu : vagues courtes de 1 à 20 m).
uniform sampler2D detail_mer : filter_linear_mipmap, repeat_enable;
uniform float avec_detail = 0.0;

varying vec2 position_mer;
varying vec2 position_absolue;
varying float facteur;
varying float hauteur;

const int VAGUES_MAX = 12;
const vec2 RIDES[VAGUES_MAX] = vec2[](vec2(97.0, -71.0), vec2(-149.0, -113.0), vec2(131.0, 157.0),
		vec2(-211.0, 89.0), vec2(229.0, -167.0), vec2(-103.0, 263.0), vec2(311.0, 127.0), vec2(-281.0, -239.0),
		vec2(353.0, -293.0), vec2(-401.0, 197.0), vec2(173.0, 433.0), vec2(467.0, 241.0));
const float PENTES_RIDES[VAGUES_MAX] = float[](0.035, 0.032, 0.03, 0.03, 0.028, 0.028, 0.025, 0.025, 0.022,
		0.022, 0.02, 0.02);
const float DEUX_PI = 6.283185307179586;

void vertex() {
	position_mer = VERTEX.xz + decalage;
	position_absolue = vec2(VERTEX.x + position_navire.x, -VERTEX.z + position_navire.y);
	float loin = length(VERTEX.xz);
	facteur = facteur_vagues(position_absolue, VERTEX.xz, hs);
	vec3 d = deplacement_vagues(position_mer, loin) * facteur;
	hauteur = d.y;
	VERTEX += d;
	VERTEX.y -= abaissement(VERTEX);
}

vec2 train(vec2 onde, float pente_train, float empreinte) {
	vec2 k = onde * (DEUX_PI / 1000.0);
	float nombre = length(k);
	float longueur = DEUX_PI / nombre;
	float garde = clamp(1.0 - 4.0 * empreinte / longueur, 0.0, 1.0);
	float phase = dot(k, position_mer) - sqrt(9.81 * nombre) * temps;
	return pente_train * garde * cos(phase) * k / nombre;
}

// Bruit de valeur périodique de `periode` cellules (la mer reste périodique de 1 000 m : voir `decalage`).
float bruit_periodique(vec2 p, float periode) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	float a = hachage12(mod(i, periode));
	float b = hachage12(mod(i + vec2(1.0, 0.0), periode));
	float c = hachage12(mod(i + vec2(0.0, 1.0), periode));
	float d = hachage12(mod(i + vec2(1.0, 1.0), periode));
	return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// Pente (gradient) du clapot : bruit de cellule `cellule` m, différences centrées.
vec2 clapot(vec2 p, float cellule, vec2 glissement, float empreinte) {
	float periode = 1000.0 / cellule;
	vec2 q = p / cellule + glissement;
	float h = 0.2;
	float gx = bruit_periodique(q + vec2(h, 0.0), periode) - bruit_periodique(q - vec2(h, 0.0), periode);
	float gy = bruit_periodique(q + vec2(0.0, h), periode) - bruit_periodique(q - vec2(0.0, h), periode);
	float garde = clamp(1.0 - 3.0 * empreinte / cellule, 0.0, 1.0);
	return vec2(gx, gy) / (2.0 * h) * garde;
}

// --- Écume du niveau compatibilité (vagues de Gerstner) ---
// Avec une douzaine de trains de Gerstner, les crêtes sont longues et régulières : un seuil sur la crête seule donne
// des bandes d'écume continues, peu crédibles. Ici (0.15.1, choix de rendu, ESTIME, réglé sur les captures de la
// timonerie et de l'aileron par force 5, 7 et 9), un mouton naît là où se cumulent :
// - le sommet d'une vague (hauteur au pixel, en écarts types σ = Hs/4 de la mer : la somme des trains suit à peu près
//   une loi normale), sur sa face sous le vent (là où la crête déferle) ;
// - un groupe de vagues plus raide (bruit de 0,5·λp qui avance à la vitesse de groupe : les moutons vont par groupes) ;
// - un bruit de taches de 0,07·λp le long des crêtes et de 0,035·λp en travers, qui coupe chaque crête en moutons
//   séparés (quelques mètres à une quinzaine de mètres par force 7).
// Le score (somme pondérée de ces termes, écart type ≈ 1,28 relevé sur un échantillon de la mer de Gerstner) est
// seuillé au quantile de la fraction couverte voulue (loi normale, approximation d'Abramowitz et Stegun 26.2.23) :
// 2·W de Monahan et O'Muircheartaigh (1980), au plus 20 % (≈ 1,8 % par force 5, 8,6 % par force 7, 20 % par force 9),
// moins que les 0,9·√W de l'océan FFT, dont l'écume suit mieux les crêtes. Au loin, quand les taches deviennent plus
// petites que le pixel, la mer prend la couverture moyenne (pas de bandes). Bruits ancrés dans les positions absolues
// (pas de saut quand le navire passe un multiple de 1 000 m).
const float ECART_SCORE_GERSTNER = 1.28;

// Quantile de la loi normale centrée réduite pour une probabilité de dépassement p ≤ 0,5 (Abramowitz et Stegun 1964,
// 26.2.23, erreur < 4,5·10⁻⁴).
float quantile_normal(float p) {
	float t = sqrt(-2.0 * log(clamp(p, 1e-6, 0.5)));
	return t - (2.515517 + 0.802853 * t + 0.010328 * t * t) / (1.0 + 1.432788 * t + 0.189269 * t * t + 0.001308 * t * t * t);
}

float moutons_gerstner(vec2 gradient_vagues, float empreinte, float h, vec2 absolue) {
	float sigma = max(0.25 * hs, 0.02);
	float eta = h / sigma;
	float lp = max(longueur_pic, 2.0);
	vec2 travers = vec2(-sens_vent.y, sens_vent.x);
	vec2 pa = vec2(absolue.x, -absolue.y);    // plan de la scène (X, Z), absolu
	float vitesse_groupe = 0.5 * sqrt(9.81 * lp / 6.283185);
	vec2 pg = pa - sens_vent * temps * vitesse_groupe;
	float groupe = bruit_valeur(vec2(dot(pg, sens_vent), dot(pg, travers)) / (0.5 * lp) + vec2(2.3, 5.9));
	float cellule = max(0.07 * lp, 0.6);
	vec2 pc = pa - sens_vent * temps * 2.0 * vitesse_groupe;          // les taches suivent les crêtes
	vec2 qf = vec2(dot(pc, sens_vent) * 2.0, dot(pc, travers)) / cellule;
	float garde_fine = clamp(1.5 - empreinte / cellule, 0.0, 1.0);
	float tache = 0.65 * bruit_valeur(qf) + 0.35 * bruit_valeur(qf * 2.9 + vec2(4.7, 1.3));
	// Face sous le vent : la hauteur décroît dans le sens du vent (pente typique ≈ 2π·σ·1,4/λp).
	float pente_typique = 8.8 * sigma / lp;
	float face = smoothstep(-0.3, 0.8, -dot(gradient_vagues, sens_vent) / max(pente_typique, 1e-4));
	float score = eta + 1.5 * (groupe - 0.5) + 4.0 * (tache - 0.5) + 0.8 * (face - 0.5);
	float dose = clamp(2.0 * moutons, 0.001, 0.2);
	float seuil = ECART_SCORE_GERSTNER * quantile_normal(dose);
	// Cœur blanc, bords translucides (écume qui se défait) ; dentelle : trouées de 0,3 cellule étirées dans le lit du
	// vent (l'écume traîne derrière la crête) et grain de 0,8 à 0,25 m, chacun effacé sous le pixel.
	float mouton = smoothstep(seuil - 0.1, seuil + 0.7, score);
	float trouee = 0.3 * cellule;
	float garde_trouee = clamp(1.5 - empreinte / trouee, 0.0, 1.0);
	float moyen = mix(0.5, bruit_valeur(vec2(dot(pa, sens_vent) / (2.0 * trouee), dot(pa, travers) / trouee)
			+ vec2(6.1, 0.7)), garde_trouee);
	float dentelle_garde = clamp(1.0 - 3.0 * empreinte, 0.0, 1.0);
	float grain = mix(0.5, 0.6 * bruit_valeur(pa * 1.25 + vec2(3.3, 7.1))
			+ 0.4 * bruit_valeur(pa * 4.0 + vec2(1.7, 2.9)), dentelle_garde);
	float dentelle = 0.55 * moyen + 0.45 * grain;
	mouton *= smoothstep(0.32, 0.72, dentelle + 0.15 * mouton) * 0.85;
	// Au loin : couverture moyenne, atténuée (écume vue par la tranche).
	return mix(0.4 * dose, mouton, garde_fine);
}

// Traînées du niveau compatibilité : filets de 25 m le long du vent et ≈ 1 m en travers, par paquets (bruit de
// 12 m), plus rares et plus translucides que sur l'océan FFT ; ils ne glissent pas.
float trainees_gerstner(float empreinte, vec2 absolue) {
	vec2 pa = vec2(absolue.x, -absolue.y);
	vec2 travers = vec2(-sens_vent.y, sens_vent.x);
	vec2 r = vec2(dot(pa, sens_vent) / 25.0, dot(pa, travers) / 1.1);
	float trame = 0.65 * bruit_valeur(r) + 0.35 * bruit_valeur(r * vec2(2.1, 2.7) + vec2(9.1, 2.2));
	float paquets = bruit_valeur(vec2(dot(pa, sens_vent) / 40.0, dot(pa, travers) / 12.0) + vec2(5.5, 1.7));
	float garde = clamp(1.0 - 2.0 * empreinte / 1.1, 0.0, 1.0);
	float trainee = smoothstep(0.66 - 0.1 * trainees, 0.86, trame) * smoothstep(0.4, 0.75, paquets) * trainees;
	trainee = mix(trainee, 0.06 * trainees, 1.0 - garde);
	return trainee * 0.5;
}

void fragment() {
	vec2 derivees = fwidth(position_mer);
	float empreinte = max(derivees.x, derivees.y);
	float loin = length(VERTEX);
	vec4 v = pentes_vagues(position_mer, empreinte);
	vec2 gradient = v.xy * facteur;
	float jacobien = mix(1.0, v.z, facteur);
	// Rides et clapot : détail fin, selon le vent (mer d'huile par calme).
	vec2 fin = vec2(0.0);
	for (int i = 0; i < VAGUES_MAX; i++) {
		if (i >= nombre_rides) {
			break;
		}
		fin += train(RIDES[i], PENTES_RIDES[i], empreinte);
	}
	if (octaves_clapot > 0) {
		fin += 0.05 * clapot(position_mer, 8.0, vec2(temps * 0.06, temps * 0.035), empreinte);
	}
	if (octaves_clapot > 1) {
		fin += 0.035 * clapot(position_mer, 3.125, vec2(-temps * 0.11, temps * 0.07), empreinte);
	}
	if (octaves_clapot > 2) {
		fin += 0.025 * clapot(position_mer, 1.25, vec2(temps * 0.17, -temps * 0.13), empreinte);
	}
	if (avec_detail > 0.5) {
		vec2 travers = vec2(-sens_vent.y, sens_vent.x);
		vec2 d1 = texture(detail_mer, (position_mer - sens_vent * temps * 1.4) / 25.0).rg * 2.0 - 1.0;
		vec2 d2 = texture(detail_mer, (vec2(dot(position_mer, travers), dot(position_mer, sens_vent))
				- vec2(0.3, 0.9) * temps) / 8.0 + 0.37).rg * 2.0 - 1.0;
		// Les trains de rides réguliers cèdent la place au bruit (moins de motifs répétés).
		fin = fin * 0.45 + 0.26 * d1 + 0.16 * d2;
	}
	gradient += fin * rides * mix(0.35, 1.0, facteur);
	vec3 normale_monde = normalize(vec3(-gradient.x, 1.0, -gradient.y));
	// Au loin, l'œil voit surtout les facettes tournées vers lui (elles masquent les autres) : normale moyenne
	// inclinée vers l'œil, ce qui modère le reflet rasant du ciel (choix de rendu).
	vec3 normale_vue = normalize((VIEW_MATRIX * vec4(normale_monde, 0.0)).xyz);
	NORMAL = normalize(normale_vue + normalize(-VERTEX) * 0.3 * smoothstep(150.0, 3000.0, loin));
	vec3 couleur = couleur_profonde.rgb;
	if (avec_fonds > 0.5) {
		vec2 uv = (position_absolue - origine_fonds) / taille_fonds;
		if (uv.x >= 0.0 && uv.x <= 1.0 && uv.y >= 0.0 && uv.y <= 1.0) {
			float profondeur = texture(profondeurs, uv).r + maree_fonds;
			couleur = mix(couleur, couleur_peu_profonde.rgb, 1.0 - smoothstep(3.0, 15.0, profondeur));
			couleur = mix(couleur, couleur_sable.rgb, 1.0 - smoothstep(0.5, 3.0, profondeur));
		}
	}
	// --- Écume ---
	// Moutons : crêtes raides (jacobien bas, ou écume accumulée de l'océan FFT), au-dessus du niveau moyen, découpées
	// par un bruit qui suit les vagues ; dose : fraction couverte de Monahan (× 6 : l'écume vue de biais, les crêtes
	// en cours de déferlement et leur traîne ; choix de rendu).
	float ecume = 0.0;
	float abri_ecume = smoothstep(0.03, 0.3, facteur);   // pas d'écume dans un bassin abrité ni contre les coques
	if (!mer_fft && moutons > 0.0002) {
		// Empreinte moyenne (géométrique) du pixel : les taches restent jusqu'à ≈ 1 km sans scintiller.
		float empreinte_moyenne = sqrt(max(derivees.x * derivees.y, 1e-8));
		ecume = moutons_gerstner(v.xy * facteur, empreinte_moyenne, v.w * facteur, position_absolue) * abri_ecume;
	} else if (moutons > 0.0002 || mer_fft) {
		// Cellules du motif (≈ 6 % de λp, diviseur de 1 000 m), allongées le long des crêtes (en travers du vent),
		// qui avancent avec les vagues (vitesse de groupe).
		float cellule = 1000.0 / max(round(1000.0 / max(0.06 * longueur_pic, 0.8)), 1.0);
		float c = 0.5 * sqrt(9.81 * max(longueur_pic, 1.0) / 6.283185);
		vec2 travers_crete = vec2(-sens_vent.y, sens_vent.x);
		vec2 pm = position_mer - sens_vent * temps * c;
		vec2 q = vec2(dot(pm, sens_vent) * 1.4, dot(pm, travers_crete) * 0.55) / cellule;
		float motif = 0.55 * bruit_valeur(q) + 0.3 * bruit_valeur(q * 2.7 + vec2(4.7, 1.3))
				+ 0.15 * bruit_valeur(q * 7.3 + vec2(1.1, 8.3));
		float crete = smoothstep(-0.1, 0.6, hauteur / max(0.5 * hs, 0.05));
		// Raideur : écume accumulée de l'océan FFT ; avec les vagues de Gerstner (peu de trains, jacobien peu
		// variable), le jacobien et la crête.
		float raide = mer_fft ? clamp(v.w * 1.5, 0.0, 1.0) : max(smoothstep(0.85, 0.35, jacobien), 0.5 * crete);
		// Score centré vers 0,5 : seuil de la fraction couverte `dose` par l'approximation logistique du quantile,
		// z ≈ ln((1 − c)/c)/1,7 ; dose : 0,9·√W (W : fraction de Monahan, moutons en train de déferler ; l'écume
		// visible comprend aussi leur traîne, vue de biais : 6 % par force 4, 9 % par force 5, 18 % par force 7),
		// au plus 30 % (choix de rendu, ESTIME).
		float score = motif + 0.35 * (crete - 0.4) + 0.5 * raide + (mer_fft ? 0.0 : 0.06);
		float dose = clamp(0.9 * sqrt(moutons), 0.002, 0.3);
		float seuil = 0.5 + 0.12 * log((1.0 - dose) / dose);
		float mouton = smoothstep(seuil, seuil + 0.16, score);
		// Écume en dentelle : cœur blanc, bords déchirés et translucides (bruit fin effacé sous le pixel).
		float fin_garde = clamp(1.0 - 4.0 * empreinte, 0.0, 1.0);
		float dentelle = bruit_valeur(position_mer * 1.3 + vec2(3.3, 7.1)) * 0.65
				+ mix(0.5, bruit_valeur(position_mer * 4.1 + vec2(1.7, 2.9)), fin_garde) * 0.35;
		mouton *= smoothstep(0.3, 0.8, dentelle + 0.45 * mouton - 0.15) * 0.9;
		// Au loin, le motif devient plus fin que le pixel : couverture moyenne.
		mouton = mix(mouton, min(dose, 0.5) * 0.6, smoothstep(0.25 * cellule, cellule, empreinte));
		ecume = mouton * abri_ecume;
	}
	// Traînées dans le lit du vent : bruit étiré (40 m le long du vent, 2,5 m en travers), qui ne glisse pas ; au niveau
	// compatibilité, filets plus minces et plus rares (trainees_gerstner).
	if (trainees > 0.0 && !mer_fft) {
		ecume = max(ecume, trainees_gerstner(empreinte, position_absolue) * abri_ecume);
	} else if (trainees > 0.0) {
		vec2 travers_vent = vec2(-sens_vent.y, sens_vent.x);
		vec2 r = vec2(dot(position_mer, sens_vent) / 30.0, dot(position_mer, travers_vent) / 4.0);
		float trame = 0.6 * bruit_valeur(r) + 0.4 * bruit_valeur(r * vec2(2.3, 3.7) + vec2(9.1, 2.2));
		float coupure = bruit_valeur(position_mer / 9.0 + vec2(5.5, 1.7));
		float garde = clamp(1.0 - 2.0 * empreinte / 4.0, 0.0, 1.0);
		float trainee = smoothstep(0.62 - 0.1 * trainees, 0.9, trame) * smoothstep(0.25, 0.65, coupure) * trainees;
		trainee *= 0.6 + 0.4 * bruit_valeur(position_mer * 0.9 + vec2(2.1, 6.4));
		trainee = mix(trainee, 0.12 * trainees, 1.0 - garde);
		ecume = max(ecume, trainee * 0.5 * abri_ecume);
	}
	ecume = clamp(ecume, 0.0, 1.0);
	ALBEDO = mix(couleur, couleur_ecume.rgb, ecume);
	ROUGHNESS = mix(mix(0.03, 0.12, smoothstep(300.0, 6000.0, loin)) + rugosite_vent, 0.8, ecume);
	METALLIC = 0.0;
	SPECULAR = mix(0.25, 0.1, ecume);
}
