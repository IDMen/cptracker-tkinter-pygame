import pygame

class InputHandler:
    def __init__(self, renderer):
        self.renderer = renderer
        self.tower_ranges = [
            (200 - 80, 200 + 80),
            (500 - 80, 500 + 80),
            (800 - 80, 800 + 80),
        ]

    def get_tower_clicked(self, pos):
        x, _ = pos
        for i, (left, right) in enumerate(self.tower_ranges):
            if left < x < right:
                return i
        return None

    def handle_event(self, game_state, event):

        if event.type == pygame.MOUSEBUTTONDOWN:

            if (game_state.won
                    and hasattr(self.renderer, 'replay_btn_rect')
                    and self.renderer.replay_btn_rect.collidepoint(event.pos)):
                game_state.reset()
                return

            if (game_state.won and game_state.win_state == "perfect"
                    and hasattr(self.renderer, 'copy_btn_rect')
                    and self.renderer.copy_btn_rect.collidepoint(event.pos)):
                try:
                    pygame.scrap.init()
                    text = getattr(self.renderer, '_algo_text', '')
                    pygame.scrap.put(pygame.SCRAP_TEXT, text.encode())
                except Exception:
                    pass
                self.renderer._copy_flash = True
                self.renderer._copy_flash_timer = 90  
                return

            if self.renderer.reset_button_rect.collidepoint(event.pos):
                game_state.reset()
                return

            if self.renderer.disk_minus_rect.collidepoint(event.pos):
                if game_state.num_disks > 3:
                    game_state.set_disk_count(game_state.num_disks - 1)
                return

            
            if self.renderer.disk_plus_rect.collidepoint(event.pos):
                if game_state.num_disks < 8:
                    game_state.set_disk_count(game_state.num_disks + 1)
                return

            self.on_mouse_down(game_state, event.pos)

        elif event.type == pygame.MOUSEMOTION:
            game_state.mouse_pos = event.pos

        elif event.type == pygame.MOUSEBUTTONUP:
            self.on_mouse_up(game_state, event.pos)

    def on_mouse_down(self, game_state, pos):
        mouse_x, mouse_y = pos

        for i, tower in enumerate(game_state.towers):

            if not tower:
                continue

            disk = tower[-1]

            tower_x = self.renderer.tower_positions[i]
            disk_width = disk * 25
            disk_height = 20

            disk_x = int(tower_x - disk_width // 2)
            disk_y = int(self.renderer.base_y - len(tower) * disk_height)

            disk_rect = pygame.Rect(disk_x, disk_y, disk_width, disk_height)

            if disk_rect.collidepoint(mouse_x, mouse_y):
                game_state.dragging_disk = tower.pop()
                game_state.drag_from = i

                game_state.drag_offset = (
                    mouse_x - disk_x,
                    mouse_y - disk_y
                )
                return
    def on_mouse_up(self, game_state, pos):
        if game_state.dragging_disk is None:
            return

        mouse_x, _ = pos
        tower_positions = self.renderer.tower_positions

        target = min(range(3), key=lambda i: abs(mouse_x - tower_positions[i]))

        if target == game_state.drag_from:
            game_state.towers[target].append(game_state.dragging_disk)

        else:
            
            if (not game_state.towers[target] or
                game_state.towers[target][-1] > game_state.dragging_disk):

                game_state.towers[target].append(game_state.dragging_disk)
                game_state.moves += 1

                if len(game_state.towers[2]) == game_state.num_disks:
                    game_state.won = True
                    if game_state.moves == game_state.get_minimum_moves():
                        game_state.win_state = "perfect"
                    else:
                        game_state.win_state = "normal"
            else:
               
                game_state.towers[game_state.drag_from].append(game_state.dragging_disk)

   
        game_state.dragging_disk = None
        game_state.drag_from = None
    
        if len(game_state.towers[2]) == game_state.num_disks:
            if game_state.moves == game_state.get_minimum_moves():
                game_state.win_state = "perfect"
            else:
                game_state.win_state = "normal"