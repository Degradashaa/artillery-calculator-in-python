"""
АРТИЛЛЕРИЙСКИЙ КАЛЬКУЛЯТОР
"""

import math
import os

class ArtilleryCalculator:
    def __init__(self):
        self.g = 9.80665
        
        self.guns = {
            "1": {
                "name": "2С19 Мста-С",
                "type": "Самоходная гаубица",
                "caliber": 0.152,
                "v0": 810,
                "mass": 43.5
            },
            "2": {
                "name": "Д-30",
                "type": "Буксируемая гаубица",
                "caliber": 0.122,
                "v0": 690,
                "mass": 21.8
            },
            "3": {
                "name": "2С3 Акация",
                "type": "Самоходная гаубица",
                "caliber": 0.152,
                "v0": 655,
                "mass": 43.5
            },
            "4": {
                "name": "2С5 Гиацинт-С",
                "type": "Самоходная пушка",
                "caliber": 0.152,
                "v0": 945,
                "mass": 46.0
            },
            "5": {
                "name": "Своя настройка",
                "type": "Пользовательская",
                "caliber": 0.152,
                "v0": 810,
                "mass": 43.5
            }
        }
    
    def clear_screen(self):
        """Очистка экрана (работает на Windows и других ОС)"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def show_guns_menu(self):
        """Показать меню выбора орудия"""
        print("\n" + "=" * 60)
        print("               ВЫБЕРИТЕ АРТИЛЛЕРИЙСКОЕ ОРУДИЕ")
        print("=" * 60)
        for key, gun in self.guns.items():
            print(f"\n  {key}. {gun['name']}")
            print(f"     {gun['type']}")
            print(f"     Калибр: {gun['caliber']*1000:.0f}-мм")
            print(f"     Нач. скорость: {gun['v0']} м/с")
            print(f"     Масса снаряда: {gun['mass']} кг")
        print()
    
    def select_gun(self):
        while True:
            self.show_guns_menu()
            choice = input("Выберите номер орудия (1-5): ").strip()
            
            if choice in self.guns:
                gun = self.guns[choice].copy()
                
                if choice == "5":
                    print("\nВведите параметры:")
                    gun["v0"] = float(input("  Начальная скорость (м/с): "))
                    gun["mass"] = float(input("  Масса снаряда (кг): "))
                    gun["caliber"] = float(input("  Калибр (м) [0.152]: ") or "0.152")
                
                return gun
            else:
                print("Неверный выбор. Попробуйте снова.")
                input("Нажмите Enter...")
                self.clear_screen()
    
    def calculate_range(self, v0, angle):
        angle_rad = math.radians(angle)
        return (v0**2 * math.sin(2 * angle_rad)) / self.g
    
    def find_angle(self, target_distance, v0, accuracy=1.0):
        max_range = self.calculate_range(v0, 45)
        
        if target_distance > max_range:
            return None, f"Цель слишком далеко! Макс. дальность: {max_range:.0f} м"
        
        if target_distance < 100:
            return None, f"Цель слишком близко! Мин. дальность: 100 м"
        
        left, right = 0.1, 89.9
        
        for _ in range(50):
            mid = (left + right) / 2
            range_mid = self.calculate_range(v0, mid)
            
            if abs(range_mid - target_distance) < accuracy:
                return mid, None
            
            if range_mid > target_distance:
                right = mid
            else:
                left = mid
        
        return (left + right) / 2, None
    
    def calculate(self, x1, y1, z1, x2, y2, z2, v0, mass, caliber):
        
        dx = x2 - x1
        dy = y2 - y1
        dz = z2 - z1
        
        horizontal_distance = math.sqrt(dx**2 + dy**2)
        straight_distance = math.sqrt(dx**2 + dy**2 + dz**2)
        
        azimuth_rad = math.atan2(dx, dy)
        azimuth_deg = math.degrees(azimuth_rad)
        if azimuth_deg < 0:
            azimuth_deg += 360
        
        if horizontal_distance > 0:
            target_angle = math.degrees(math.atan2(dz, horizontal_distance))
        else:
            target_angle = 0
        
        print("\n🔄 Подбираю угол...")
        angle, error = self.find_angle(horizontal_distance, v0)
        
        if error:
            return {"error": error}
        
        angle_rad = math.radians(angle)
        time = (2 * v0 * math.sin(angle_rad)) / self.g
        max_height = (v0**2 * math.sin(angle_rad)**2) / (2 * self.g)
        
        if abs(dz) > 0:
            height_correction = math.degrees(math.atan2(dz, horizontal_distance)) * 0.3
            angle += height_correction
            angle = max(0.1, min(89.9, angle))
        
        return {
            "azimuth": azimuth_deg,
            "angle": angle,
            "straight_distance": straight_distance,
            "horizontal_distance": horizontal_distance,
            "target_angle": target_angle,
            "time": time,
            "max_height": max_height,
            "dx": dx,
            "dy": dy,
            "dz": dz,
            "v0": v0,
            "mass": mass,
            "caliber": caliber
        }
    
    def plot_trajectory(self, v0, angle, distance, max_height, time):
        try:
            import matplotlib.pyplot as plt
            import numpy as np
            
            t = np.linspace(0, time, 500)
            angle_rad = math.radians(angle)
            x = v0 * np.cos(angle_rad) * t
            y = v0 * np.sin(angle_rad) * t - 0.5 * self.g * t**2
            y = np.maximum(y, 0)
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
            
            ax1.plot(x, y, 'b-', linewidth=2)
            ax1.set_xlabel('Дальность (м)')
            ax1.set_ylabel('Высота (м)')
            ax1.set_title('Траектория полета снаряда')
            ax1.grid(True, alpha=0.3)
            ax1.plot(distance, 0, 'ro', label=f'Цель: {distance:.0f} м')
            ax1.legend()
            
            ax2.plot(t, y, 'g-', linewidth=2)
            ax2.set_xlabel('Время (с)')
            ax2.set_ylabel('Высота (м)')
            ax2.set_title('Высота снаряда во времени')
            ax2.grid(True, alpha=0.3)
            ax2.axvline(x=time, color='r', linestyle='--', label=f'Время: {time:.1f} с')
            ax2.legend()
            
            plt.tight_layout()
            plt.show()
            
        except ImportError:
            print("\n⚠️ Для отображения графиков установите библиотеки:")
            print("   pip install matplotlib numpy")
    
    def run(self):
        """Главный цикл программы"""
        while True:
            self.clear_screen()
            print("=" * 60)
            print("                 АРТИЛЛЕРИЙСКИЙ КАЛЬКУЛЯТОР")
            print("=" * 60)
            print()
            
            gun = self.select_gun()
            
            self.clear_screen()
            print("=" * 60)
            print(f"          ВЫБРАНО ОРУДИЕ: {gun['name']}")
            print("=" * 60)
            print(f"  Тип: {gun['type']}")
            print(f"  Калибр: {gun['caliber']*1000:.0f}-мм")
            print(f"  Начальная скорость: {gun['v0']} м/с")
            print(f"  Масса снаряда: {gun['mass']} кг\n")
            
            print("Введите координаты (в метрах):")
            print("\nПозиция орудия:")
            x1 = float(input("  X (восток): "))
            y1 = float(input("  Y (север): "))
            z1 = float(input("  Z (высота): "))
            
            print("\nПозиция цели:")
            x2 = float(input("  X (восток): "))
            y2 = float(input("  Y (север): "))
            z2 = float(input("  Z (высота): "))
            
            result = self.calculate(x1, y1, z1, x2, y2, z2, 
                                    gun['v0'], gun['mass'], gun['caliber'])
            
            self.clear_screen()
            print("\n" + "=" * 60)
            print("                     РЕЗУЛЬТАТЫ")
            print("=" * 60)
            
            if "error" in result:
                print(f"\n❌ {result['error']}")
            else:
                print(f"""
📐 ГЕОМЕТРИЯ:
   └ Смещение по X (восток): {result['dx']:.1f} м
   └ Смещение по Y (север): {result['dy']:.1f} м
   └ Смещение по Z (высота): {result['dz']:.1f} м
   └ Расстояние по горизонтали: {result['horizontal_distance']:.1f} м
   └ Расстояние по прямой: {result['straight_distance']:.1f} м

🎯 НАВОДКА ОРУДИЯ:
   └ ПОВОРОТ (Азимут): {result['azimuth']:.1f}° от севера
   └ ПОДЪЕМ СТВОЛА: {result['angle']:.1f}° от горизонта
   └ Угол места цели: {result['target_angle']:.1f}°

⏱ ПОЛЕТ СНАРЯДА:
   └ Время полета: {result['time']:.1f} сек
   └ Максимальная высота: {result['max_height']:.1f} м
""")
                
                # График
                show_graph = input("\n📊 Показать график траектории? (д/н) [д]: ").lower()
                if show_graph != 'н':
                    self.plot_trajectory(
                        result['v0'], result['angle'],
                        result['horizontal_distance'],
                        result['max_height'], result['time']
                    )
            
            print("\n" + "=" * 60)
            again = input("Новый расчет? (д/н) [д]: ").lower()
            if again == 'н':
                break

if __name__ == "__main__":
    calc = ArtilleryCalculator()
    calc.run()