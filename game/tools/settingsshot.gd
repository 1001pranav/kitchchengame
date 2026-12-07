extends SceneTree
func _init() -> void:
	await process_frame
	var main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	for i in 40: await process_frame
	main.show_settings()
	for i in 30: await process_frame
	root.get_texture().get_image().save_png("/tmp/claude-0/-home-user-kitchchengame/88a2cd32-a900-5c11-92f8-d2546ba43d4a/scratchpad/settings.png")
	quit()
