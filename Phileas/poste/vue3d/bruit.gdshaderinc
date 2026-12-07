// ETDEL © 2026 — bruit procédural des shaders de la vue 3D (J8) : hachage, bruit de valeur, somme d'octaves
// hachage12 et hachage22 : « Hash without Sine » de David Hoskins (https://www.shadertoy.com/view/4djSRW), sous licence
// MIT, reproduite ci-dessous ; le reste (bruit de valeur à interpolation d'Hermite, somme d'octaves) est écrit ici
// d'après les techniques classiques (Perlin 1985 ; Ebert et al., *Texturing and Modeling: A Procedural Approach*, 2003).
//
// Hash without Sine — MIT License — Copyright (c) 2014 David Hoskins.
// Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
// documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
// rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
// permit persons to whom the Software is furnished to do so, subject to the following conditions:
// The above copyright notice and this permission notice shall be included in all copies or substantial portions of
// the Software.
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
// WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
// COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
// OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

float hachage12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

float hachage13(vec3 p3) {
	p3 = fract(p3 * 0.1031);
	p3 += dot(p3, p3.zyx + 31.32);
	return fract((p3.x + p3.y) * p3.z);
}

// Bruit de valeur 2D, de 0 à 1, interpolation d'Hermite.
float bruit_valeur(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hachage12(i), hachage12(i + vec2(1.0, 0.0)), u.x),
			mix(hachage12(i + vec2(0.0, 1.0)), hachage12(i + vec2(1.0, 1.0)), u.x), u.y);
}

// Somme de `octaves` octaves (gain 0,5, lacunarité 2,03), normée de 0 à 1.
float somme_octaves(vec2 p, int octaves) {
	float somme = 0.0;
	float amplitude = 0.5;
	float total = 0.0;
	for (int i = 0; i < 8; i++) {
		if (i >= octaves) {
			break;
		}
		somme += amplitude * bruit_valeur(p);
		total += amplitude;
		p = p * 2.03 + vec2(17.1, 9.7);
		amplitude *= 0.5;
	}
	return somme / max(total, 1e-6);
}
