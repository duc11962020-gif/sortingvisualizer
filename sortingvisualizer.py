import pygame
import random
import time

# --- Cấu hình Màn hình và Màu sắc ---
pygame.init()

# Kích thước màn hình
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
# Kích thước các thanh bar (phần tử)
BAR_WIDTH = 10
NUM_BARS = SCREEN_WIDTH // BAR_WIDTH

# Màu sắc
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)       # So sánh/Hoán đổi
BLUE = (0, 0, 255)      # Pivot
LIGHT_GRAY = (200, 200, 200) # Nền
CYAN = (0, 255, 255)     # Mặc định

# Thiết lập cửa sổ
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Sorting Visualizer")
font = pygame.font.Font(None, 36)

# --- Khởi tạo Dữ liệu (Mảng) ---
def generate_array():
    """Tạo một mảng ngẫu nhiên"""
    array = [random.randint(50, SCREEN_HEIGHT - 50) for _ in range(NUM_BARS)]
    return array

# --- Hàm Vẽ và Hiển thị ---
def draw_text(text, x, y, color=BLACK):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))

def draw_bars(array, comparisons=[], swaps=[], pivot_index=-1):
    """
    Vẽ các thanh bar, tô màu theo trạng thái
    """
    screen.fill(LIGHT_GRAY) 

    for i, val in enumerate(array):
        # Xác định màu sắc
        color = CYAN 
        if i in comparisons or i in swaps:
            color = RED 
        elif i == pivot_index:
            color = BLUE
        
        # Vị trí và kích thước thanh bar
        x = i * BAR_WIDTH
        y = SCREEN_HEIGHT - val 
        height = val
        width = BAR_WIDTH - 1 

        pygame.draw.rect(screen, color, (x, y, width, height))

# --- Thuật toán Sắp xếp (sử dụng Generator) ---

# 1. Bubble Sort
def bubble_sort(array):
    n = len(array)
    for i in range(n):
        for j in range(0, n - i - 1):
            # So sánh
            yield array, [j, j+1], [], -1 
            
            if array[j] > array[j + 1]:
                # Hoán đổi
                array[j], array[j + 1] = array[j + 1], array[j]
                yield array, [], [j, j+1], -1 
    return array

# 2. Quick Sort
def quick_sort(array, low, high):
    if low < high:
        P = yield from partition(array, low, high)
        yield from quick_sort(array, low, P - 1)
        yield from quick_sort(array, P + 1, high)

def partition(array, low, high):
    pivot = array[high]
    i = low - 1 
    
    # Đánh dấu Pivot
    yield array, [], [], high

    for j in range(low, high):
        # So sánh
        yield array, [i+1, j], [], high
        
        if array[j] <= pivot:
            i = i + 1
            # Hoán đổi
            array[i], array[j] = array[j], array[i]
            yield array, [], [i, j], high
    
    # Đặt pivot vào đúng vị trí
    array[i + 1], array[high] = array[high], array[i + 1]
    yield array, [], [i+1, high], -1
    
    return i + 1

# 3. Merge Sort
def merge_sort(array, l, r):
    if l < r:
        m = (l + r) // 2
        yield from merge_sort(array, l, m)
        yield from merge_sort(array, m + 1, r)
        yield from merge(array, l, m, r)

def merge(array, l, m, r):
    n1 = m - l + 1
    n2 = r - m
    
    L = array[l: l + n1]
    R = array[m + 1: m + 1 + n2]
    
    i = j = 0
    k = l
    
    while i < n1 and j < n2:
        # So sánh
        yield array, [l + i, m + 1 + j], [], -1
        
        if L[i] <= R[j]:
            array[k] = L[i]
            i += 1
        else:
            array[k] = R[j]
            j += 1
        
        # Gán/Hoán đổi
        yield array, [], [k], -1
        k += 1
        
    while i < n1:
        array[k] = L[i]
        yield array, [], [k], -1
        i += 1
        k += 1

    while j < n2:
        array[k] = R[j]
        yield array, [], [k], -1
        j += 1
        k += 1

# --- Vòng lặp Chính ---
def main():
    array = generate_array()
    
    # Khởi tạo Generator (dùng bản sao mảng)
    def init_generators(arr):
        return {
            "Bubble Sort": bubble_sort(arr[:]),
            "Quick Sort": quick_sort(arr[:], 0, len(arr) - 1),
            "Merge Sort": merge_sort(arr[:], 0, len(arr) - 1)
        }
    
    generators = init_generators(array)
    
    current_array = array
    sort_generator = None
    sort_name = "None"
    
    running = True
    clock = pygame.time.Clock()
    
    while running:
        clock.tick(60)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Xử lý phím bấm
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r: # Reset
                    array = generate_array()
                    current_array = array
                    generators = init_generators(array)
                    sort_generator = None
                    sort_name = "None"
                
                if event.key == pygame.K_b: # Bubble Sort
                    current_array = array[:] 
                    sort_generator = generators["Bubble Sort"]
                    sort_name = "Bubble Sort"

                if event.key == pygame.K_q: # Quick Sort
                    current_array = array[:]
                    sort_generator = generators["Quick Sort"]
                    sort_name = "Quick Sort"

                if event.key == pygame.K_m: # Merge Sort
                    current_array = array[:]
                    sort_generator = generators["Merge Sort"]
                    sort_name = "Merge Sort"

        # --- Logic Sắp xếp ---
        if sort_generator:
            try:
                current_array, comparisons, swaps, pivot = next(sort_generator)
                draw_bars(current_array, comparisons, swaps, pivot)
                # Tăng tốc độ hiển thị bước sắp xếp
                time.sleep(0.01) 
                
            except StopIteration:
                sort_generator = None
                # Đánh dấu hoàn thành bằng cách tô màu cuối cùng
                draw_bars(current_array, [], list(range(len(current_array))), -1) 
                
        else:
            # Vẽ trạng thái hiện tại (hoặc đã kết thúc)
            if sort_name != "None" and len(current_array) == len(array):
                 # Nếu đã kết thúc, vẽ màu xanh lá
                 draw_bars(current_array, [], list(range(len(current_array))), -1) 
            else:
                 draw_bars(current_array)


        # --- Hiển thị Thông tin ---
        draw_text(f"Algorithm: {sort_name}", 10, 10)
        draw_text("Controls: (R) Reset | (B) Bubble | (Q) Quick | (M) Merge", 10, 40)
        
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()