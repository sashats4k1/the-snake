import random

import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 40
FPS = 6
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

BOARD_BACKGROUND_COLOR = (0, 0, 0)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 200, 0)


class GameObject:
    """Базовый объект игрового поля."""

    def __init__(self, position=(0, 0), body_color=BOARD_BACKGROUND_COLOR):
        self.position = position
        self.body_color = body_color

    def draw(self, surface):
        """Задаёт интерфейс отрисовки."""
        pass


class Apple(GameObject):
    """Яблоко на свободной клетке."""

    def __init__(self, snake_positions=None):
        center_pos = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        super().__init__(center_pos, APPLE_COLOR)
        self.randomize_position(snake_positions or [])

    def randomize_position(self, snake_positions=None):
        """Выбирает свободную клетку для яблока."""
        occupied = set(snake_positions or [])
        free = [
            (x, y)
            for x in range(0, SCREEN_WIDTH, GRID_SIZE)
            for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
            if (x, y) not in occupied
        ]
        self.position = random.choice(free) if free else None

    def draw(self, surface):
        """Рисует яблоко."""
        rect = pygame.Rect(
            self.position[0], self.position[1],
            GRID_SIZE, GRID_SIZE,
        )
        pygame.draw.rect(surface, self.body_color, rect)


class Snake(GameObject):
    """Змейка и её движение по полю."""

    def __init__(self):
        center_pos = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        super().__init__(center_pos, SNAKE_COLOR)
        self.positions = []
        self.direction = (1, 0)
        self.next_direction = None
        self.last = None
        self.reset()

    def reset(self):
        """Возвращает змейку в центр поля с длиной один."""
        start_x = (SCREEN_WIDTH // 2) // GRID_SIZE * GRID_SIZE
        start_y = (SCREEN_HEIGHT // 2) // GRID_SIZE * GRID_SIZE
        self.length = 1
        self.position = (start_x, start_y)
        self.positions = [self.position]
        self.last = None
        directions = [RIGHT, LEFT, DOWN, UP]
        self.direction = random.choice(directions)
        self.next_direction = None

    def update_direction(self):
        """Меняет направление и запрещает разворот на 180 градусов."""
        if self.next_direction:
            if (self.direction[0] != -self.next_direction[0]
                    or self.direction[1] != -self.next_direction[1]):
                self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну клетку с переходом через край."""
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction

        new_x = (head_x + dir_x * GRID_SIZE) % SCREEN_WIDTH
        new_y = (head_y + dir_y * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_x, new_y)

        self.position = new_head
        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def get_head_position(self):
        """Возвращает координаты головы."""
        return self.positions[0]

    def draw(self, surface):
        """Стирает старый хвост и рисует змейку."""
        if self.last:
            rect = pygame.Rect(
                self.last[0], self.last[1],
                GRID_SIZE, GRID_SIZE,
            )
            pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, rect)

        for segment in self.positions:
            rect = pygame.Rect(
                segment[0], segment[1],
                GRID_SIZE, GRID_SIZE,
            )
            pygame.draw.rect(surface, self.body_color, rect)


def handle_keys(snake):
    """Обрабатывает стрелки и закрытие окна."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            directions = {
                pygame.K_UP: UP, pygame.K_DOWN: DOWN,
                pygame.K_LEFT: LEFT, pygame.K_RIGHT: RIGHT,
            }
            if event.key in directions:
                snake.next_direction = directions[event.key]


def main():
    """Запускает игровой цикл."""
    pygame.init()
    pygame.display.set_caption("Змейка")

    snake = Snake()
    apple = Apple(snake.positions)

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head = snake.get_head_position()

        if head in snake.positions[1:]:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            apple.randomize_position(snake.positions)
            continue

        if head == apple.position:
            snake.length += 1
            if snake.last is not None:
                snake.positions.append(snake.last)
                snake.last = None
            apple.randomize_position(snake.positions)

        if apple.position is None:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            apple.randomize_position(snake.positions)
        snake.draw(screen)
        apple.draw(screen)

        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
