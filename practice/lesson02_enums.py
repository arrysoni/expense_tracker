from app.models import Category

print(Category.FOOD.name)       # 1 FOOD

print(Category.FOOD.value)      # 2 food

print(Category("food"))         # 3 Category.FOOD

print(Category.FOOD == "food")  # 4 True

try:
    print(Category("banana"))         # 5 Crashes with ValueError
except ValueError as error:
    print("5 ValueError:", error)     # 'banana' is not a valid Category




