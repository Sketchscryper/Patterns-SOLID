# Задание.
# Создайте приложение для эмуляции работа киоска по продаже хот-догов.
# Приложение должно иметь следующую функциональность:
# 1. Пользователь может выбрать из трёх стандартных рецептов хот-дога или создать свой рецепт.
# 2. Пользователь может выбирать добавлять ли майонез, горчицу, кетчуп, топпинги
# (сладкий лук, халапеньо, чили, соленный огурец и т.д.).
# 3. Информацию о заказанном хот-доге нужно отображать на экран и сохранять в файл.
# 4. Если пользователь заказывает от трёх хот-догов нужно предусмотреть скидку.
# Скидка зависит от количества хот-догов.
# 5. Расчет может производиться, как наличными, так и картой.
# 6. Необходимо иметь возможность просмотреть количество проданных хот-догов, выручку, прибыль.
# 7. Необходимо иметь возможность просмотреть информацию о наличии компонентов для создания хот-дога.
# 8. Если компоненты для создания хот-догов заканчиваются нужно вывести информационное сообщение
# о тех компонентах, которые требуется приобрести.
# 9. Классы приложения должны быть построены с учетом принципов SOLID и паттернов проектирования.

from abc import ABC, abstractmethod
from typing import List
import json

# --- ИНГРЕДИЕНТЫ ---
class Ingredient:
    def __init__(self, name: str, price: float, quantity: int = 100):
        self.name = name
        self.price = price
        self.quantity = quantity

    def use(self, amount: int = 1):
        if self.quantity < amount:
            raise Exception(f"Недостаточно {self.name}")
        self.quantity -= amount


# --- РЕЦЕПТЫ ---
class HotDogRecipe:
    def __init__(self, name: str, ingredients: List[str]):
        self.name = name
        self.ingredients = ingredients


STANDARD_RECIPES = {
    "Classic": HotDogRecipe("Classic", ["bun", "sausage", "ketchup", "mustard"]),
    "Spicy": HotDogRecipe("Spicy", ["bun", "sausage", "chili", "jalapeno"]),
    "Sweet": HotDogRecipe("Sweet", ["bun", "sausage", "sweet_onion", "ketchup"])
}

# --- СБОРЩИК ХОТ-ДОГА (Builder) ---
class HotDog:
    def __init__(self, name: str):
        self.name = name
        self.ingredients = []

    def add_ingredient(self, ingredient: Ingredient):
        self.ingredients.append(ingredient)

    def calculate_price(self):
        return sum(i.price for i in self.ingredients)


class HotDogBuilder:
    def __init__(self, inventory):
        self.hotdog = HotDog("Custom")
        self.inventory = inventory

    def add(self, name: str):
        ingredient = self.inventory.get_ingredient(name)
        ingredient.use()
        self.hotdog.add_ingredient(ingredient)
        return self

    def build(self):
        return self.hotdog

# --- СТРАТЕГИЯ ОПЛАТЫ ---
class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount: float):
        pass

class CashPayment(PaymentStrategy):
    def pay(self, amount: float):
        print(f"Оплачено наличными: {amount}₽")


class CardPayment(PaymentStrategy):
    def pay(self, amount: float):
        print(f"Оплачено картой: {amount}₽")

# --- СКЛАД ИНГРЕДИЕНТОВ ---
class Inventory:
    def __init__(self):
        self.ingredients = {
            "bun": Ingredient("Булочка", 20),
            "sausage": Ingredient("Сосиска", 30),
            "ketchup": Ingredient("Кетчуп", 5),
            "mustard": Ingredient("Горчица", 5),
            "mayonnaise": Ingredient("Майонез", 5),
            "sweet_onion": Ingredient("Сладкий лук", 10),
            "jalapeno": Ingredient("Халапеньо", 15),
            "chili": Ingredient("Чили", 10),
            "pickle": Ingredient("Солёный огурец", 10),
        }

    def get_ingredient(self, name: str) -> Ingredient:
        if name not in self.ingredients:
            raise Exception(f"Ингредиент {name} не найден.")
        return self.ingredients[name]

    def check_stock(self):
        low_stock = [i.name for i in self.ingredients.values() if i.quantity < 5]
        if low_stock:
            print("⚠ Необходимо закупить:", ", ".join(low_stock))

    def print_inventory(self):
        for ing in self.ingredients.values():
            print(f"{ing.name}: {ing.quantity} шт.")

# --- ЗАКАЗ ---
class Order:
    def __init__(self):
        self.hotdogs = []

    def add_hotdog(self, hotdog: HotDog):
        self.hotdogs.append(hotdog)

    def calculate_total(self):
        total = sum(hd.calculate_price() for hd in self.hotdogs)
        discount = self._calculate_discount()
        return total * (1 - discount)

    def _calculate_discount(self):
        if len(self.hotdogs) >= 5:
            return 0.2
        elif len(self.hotdogs) >= 3:
            return 0.1
        return 0.0

    def print_order(self):
        for idx, hd in enumerate(self.hotdogs, 1):
            print(f"{idx}. {hd.name} - {hd.calculate_price()}₽")
        print(f"Итого со скидкой: {self.calculate_total():.2f}₽")

# --- ОТЧЕТ ---
class SalesReport:
    def __init__(self):
        self.total_sales = 0
        self.total_hotdogs = 0

    def record_sale(self, order: Order):
        self.total_hotdogs += len(order.hotdogs)
        self.total_sales += order.calculate_total()

    def print_report(self):
        print(f"Продано хот-догов: {self.total_hotdogs}")
        print(f"Выручка: {self.total_sales}₽")

# --- ФАЙЛ ЗАКАЗА ---
class FileManager:
    def save_order(self, order: Order, filename: str = "orders.json"):
        data = []
        for hotdog in order.hotdogs:
            data.append({
                "name": hotdog.name,
                "ingredients": [i.name for i in hotdog.ingredients],
                "price": hotdog.calculate_price()
            })
        with open(filename, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

# --- ПРИМЕР ИСПОЛЬЗОВАНИЯ ---
def main():
    inventory = Inventory()
    report = SalesReport()
    file_manager = FileManager()

    print("Добро пожаловать в киоск хот-догов!")
    order = Order()

    while True:
        print("\n1. Стандартный хот-дог\n2. Создать свой\n3. Завершить заказ")
        choice = input("Выбор: ")

        if choice == "1":
            print("Выберите рецепт:")
            for i, name in enumerate(STANDARD_RECIPES.keys(), 1):
                print(f"{i}. {name}")
            idx = int(input("Номер: ")) - 1
            recipe = list(STANDARD_RECIPES.values())[idx]

            builder = HotDogBuilder(inventory)
            for ing in recipe.ingredients:
                builder.add(ing)
            hotdog = builder.build()
            hotdog.name = recipe.name
            order.add_hotdog(hotdog)

        elif choice == "2":
            builder = HotDogBuilder(inventory)
            print("Введите ингредиенты через запятую (bun, sausage, ketchup и т.д.):")
            ing_names = input().split(",")
            for ing in ing_names:
                builder.add(ing.strip())
            hotdog = builder.build()
            order.add_hotdog(hotdog)

        elif choice == "3":
            break

    order.print_order()
    inventory.check_stock()

    print("Выберите способ оплаты:\n1. Наличные\n2. Карта")
    pay_method = input("Способ: ")
    payment = CashPayment() if pay_method == "1" else CardPayment()
    payment.pay(order.calculate_total())

    file_manager.save_order(order)
    report.record_sale(order)

    print("\n--- Отчёт ---")
    report.print_report()
    print("\n--- Остатки ---")
    inventory.print_inventory()

if __name__ == "__main__":
    main()
