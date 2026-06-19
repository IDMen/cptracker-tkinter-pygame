class GameState:
    def __init__(self, num_disks=3):
        self.num_disks = num_disks
        self.win_state = None
        self.won = False
        self.reset()

    def reset(self):
        self.towers = [list(range(self.num_disks, 0, -1)), [], []]
        self.moves = 0
        self.selected_tower = None
        self.dragging_disk = None
        self.drag_from = None
        self.mouse_pos = (0, 0)
        self.won = False
        self.win_state = None

    def can_move(self, from_index, to_index):
        if from_index == to_index:
            return False

        if not self.towers[from_index]:
            return False

        if not self.towers[to_index]:
            return True

        return self.towers[from_index][-1] < self.towers[to_index][-1]

    def move_disk(self, from_index, to_index):
        if not self.can_move(from_index, to_index):
            return False

        disk = self.towers[from_index].pop()
        self.towers[to_index].append(disk)
        self.moves += 1

        print("AFTER MOVE:", self.towers) 

        if self.check_win():
            print("WIN DETECTED ✅")      
            self.won = True

        return True

    def set_disk_count(self, new_count):
        self.num_disks = new_count
        self.reset()

    def is_win(self):
        return len(self.towers[2]) == self.num_disks

    def get_minimum_moves(self):
        return (2 ** self.num_disks) - 1
    def check_win(self):

        if len(self.towers[2]) == self.num_disks:

            if self.moves == self.get_minimum_moves():
                return "perfect"   
            else:
                return "normal"    

        return None