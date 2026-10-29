# Source : GodotOceanWaves, Ethan Truong (2Retr0), https://github.com/2Retr0/GodotOceanWaves (commit a171446,
# 27/09/2024), assets/water/wave_generator.gd, licence MIT (texte dans LICENSE).
# Modifié pour Pytheas (ETDEL, 2026) : sans class_name ni nœud (objet appelé par phileas/poste/vue3d/mer_fft.gd) ;
# chemins des shaders ; paramètres des cascades en dictionnaires, donnés directement (alpha et pulsation de pic du
# spectre JONSWAP calculés par Pytheas d'après l'état de la mer, bande de nombres d'onde [k_min, k_max[ de chaque
# cascade) ; toutes les cascades mises à jour dans la même liste de calcul (pas d'étalement sur plusieurs images) ;
# profondeur du spectre TMA réglable ; un jeu de descripteurs par pipeline (Godot 4.7 vérifie que l'accès en
# écriture déclaré par chaque shader correspond au jeu lié). Le pipeline (spectre, modulation, FFT de Stockham, transposition, dépaquetage
# des déplacements, des pentes et de l'écume) est celui de l'original.
extends RefCounted
## Handles the compute pipeline for wave spectra generation/FFT.

const RenderingContext := preload("res://addons/godot_ocean_waves/render_context.gd")
const SHADERS := "res://addons/godot_ocean_waves/shaders/"

var map_size : int
var num_cascades : int
var depth := 100.0
var context : Object
var pipelines : Dictionary
var descriptors : Dictionary


## Vrai si le calcul sur la carte graphique est possible (moteur Forward+ ou Mobile, pas Compatibility ni sans
## affichage).
static func available() -> bool:
	return RenderingServer.get_rendering_device() != null


func init_gpu(size : int, cascades : int) -> bool:
	map_size = size
	num_cascades = maxi(2, cascades) # FIXME (original) : au moins deux couches pour un tableau de textures.
	# --- DEVICE/SHADER CREATION ---
	if not available():
		return false
	if not context: context = RenderingContext.create(RenderingServer.get_rendering_device())
	var spectrum_compute_shader : RID = context.load_shader(SHADERS + 'spectrum_compute.glsl')
	var fft_butterfly_shader : RID = context.load_shader(SHADERS + 'fft_butterfly.glsl')
	var spectrum_modulate_shader : RID = context.load_shader(SHADERS + 'spectrum_modulate.glsl')
	var fft_compute_shader : RID = context.load_shader(SHADERS + 'fft_compute.glsl')
	var transpose_shader : RID = context.load_shader(SHADERS + 'transpose.glsl')
	var fft_unpack_shader : RID = context.load_shader(SHADERS + 'fft_unpack.glsl')
	for s : RID in [spectrum_compute_shader, fft_butterfly_shader, spectrum_modulate_shader, fft_compute_shader,
			transpose_shader, fft_unpack_shader]:
		if not s.is_valid():
			return false

	# --- DESCRIPTOR PREPARATION ---
	var dims := Vector2i(map_size, map_size)
	var num_fft_stages := int(log(map_size) / log(2))

	descriptors[&'spectrum'] = context.create_texture(dims, RenderingDevice.DATA_FORMAT_R32G32B32A32_SFLOAT, RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT, num_cascades)
	descriptors[&'butterfly_factors'] = context.create_storage_buffer(num_fft_stages*map_size * 4 * 4)         # Size: (#FFT stages * map size * sizeof(vec4))
	descriptors[&'fft_buffer'] = context.create_storage_buffer(num_cascades * map_size*map_size * 4*2 * 2 * 4) # Size: (map size^2 * 4 FFTs * 2 temp buffers (for Stockham FFT) * sizeof(vec2))
	descriptors[&'displacement_map'] = context.create_texture(dims, RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT, num_cascades)
	descriptors[&'normal_map'] = context.create_texture(dims, RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, RenderingDevice.TEXTURE_USAGE_STORAGE_BIT | RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT, num_cascades)

	var spectrum_set : RID = context.create_descriptor_set([descriptors[&'spectrum']], spectrum_compute_shader, 0)
	var fft_butterfly_set : RID = context.create_descriptor_set([descriptors[&'butterfly_factors']], fft_butterfly_shader, 0)
	var fft_compute_set : RID = context.create_descriptor_set([descriptors[&'butterfly_factors'], descriptors[&'fft_buffer']], fft_compute_shader, 0)
	var fft_buffer_set : RID = context.create_descriptor_set([descriptors[&'fft_buffer']], spectrum_modulate_shader, 1)
	var unpack_set : RID = context.create_descriptor_set([descriptors[&'displacement_map'], descriptors[&'normal_map']], fft_unpack_shader, 0)
	var modulate_spectrum_set : RID = context.create_descriptor_set([descriptors[&'spectrum']], spectrum_modulate_shader, 0)
	var unpack_buffer_set : RID = context.create_descriptor_set([descriptors[&'fft_buffer']], fft_unpack_shader, 1)
	var transpose_set : RID = context.create_descriptor_set([descriptors[&'butterfly_factors'], descriptors[&'fft_buffer']], transpose_shader, 0)

	# --- COMPUTE PIPELINE CREATION ---
	pipelines[&'spectrum_compute'] = context.create_pipeline([map_size/16, map_size/16, 1], [spectrum_set], spectrum_compute_shader)
	pipelines[&'spectrum_modulate'] = context.create_pipeline([map_size/16, map_size/16, 1], [modulate_spectrum_set, fft_buffer_set], spectrum_modulate_shader)
	pipelines[&'fft_butterfly'] = context.create_pipeline([map_size/2/64, num_fft_stages, 1], [fft_butterfly_set], fft_butterfly_shader)
	pipelines[&'fft_compute'] = context.create_pipeline([1, map_size, 4], [fft_compute_set], fft_compute_shader)
	pipelines[&'transpose'] = context.create_pipeline([map_size/32, map_size/32, 4], [transpose_set], transpose_shader)
	pipelines[&'fft_unpack'] = context.create_pipeline([map_size/16, map_size/16, 1], [unpack_set, unpack_buffer_set], fft_unpack_shader)

	# We only need to generate butterfly factors once for each map_size.
	var compute_list : int = context.compute_list_begin()
	pipelines[&'fft_butterfly'].call(context, compute_list)
	context.compute_list_end()
	return true


func displacement_rid() -> RID:
	return descriptors[&'displacement_map'].rid if descriptors.has(&'displacement_map') else RID()


func normal_rid() -> RID:
	return descriptors[&'normal_map'].rid if descriptors.has(&'normal_map') else RID()


## Une cascade : {tile_length (m), k_min, k_max (rad/m), alpha, peak_frequency (rad/s), wind_speed (m/s),
## angle (rad, sens de l'original), swell, detail, spread, whitecap, seed (Vector2i), time (s), regenerate (bool),
## foam_grow_rate, foam_decay_rate}.
func _update(compute_list : int, cascade_index : int, params : Dictionary) -> void:
	var tile := float(params["tile_length"])
	## --- WAVE SPECTRA UPDATE ---
	if params.get("regenerate", true):
		var seed : Vector2i = params["seed"]
		pipelines[&'spectrum_compute'].call(context, compute_list, RenderingContext.create_push_constant([seed.x, seed.y,
				tile, tile, float(params["alpha"]), float(params["peak_frequency"]), float(params["wind_speed"]),
				float(params["angle"]), depth, float(params["swell"]), float(params["detail"]), float(params["spread"]),
				cascade_index, float(params["k_min"]), float(params["k_max"])]))
		params["regenerate"] = false
	pipelines[&'spectrum_modulate'].call(context, compute_list, RenderingContext.create_push_constant([tile, tile, depth,
			float(params["time"]), cascade_index]))

	## --- WAVE SPECTRA INVERSE FOURIER TRANSFORM ---
	var fft_push_constant := RenderingContext.create_push_constant([cascade_index])
	# Note: We need not do a second transpose after computing FFT on rows since rotating the wave by
	#       PI/2 doesn't affect it visually.
	pipelines[&'fft_compute'].call(context, compute_list, fft_push_constant)
	pipelines[&'transpose'].call(context, compute_list, fft_push_constant)
	context.compute_list_add_barrier(compute_list) # FIXME: Why is a barrier only needed here?!
	pipelines[&'fft_compute'].call(context, compute_list, fft_push_constant)

	## --- DISPLACEMENT/NORMAL MAP UPDATE ---
	pipelines[&'fft_unpack'].call(context, compute_list, RenderingContext.create_push_constant([cascade_index,
			float(params["whitecap"]), float(params["foam_grow_rate"]), float(params["foam_decay_rate"])]))


## Met à jour toutes les cascades (temps de chacune avancé de `delta` s).
func update(delta : float, parameters : Array) -> void:
	if context == null:
		return
	var compute_list : int = context.compute_list_begin()
	for i in range(mini(parameters.size(), num_cascades)):
		var params : Dictionary = parameters[i]
		params["time"] = float(params.get("time", 0.0)) + delta
		_update(compute_list, i, params)
		if i + 1 < parameters.size():
			context.compute_list_add_barrier(compute_list)
	context.compute_list_end()


func release() -> void:
	if context != null:
		context.free()
		context = null
	descriptors.clear()
	pipelines.clear()
