from collections import deque
from functools import total_ordering
from typing import Generic, TypeVar


@total_ordering
class Product:
    def __init__(self, sku, name, category, quantity, reorder_level=5):
        if quantity < 0 or reorder_level < 0:
            raise ValueError('Stock and reorder level cannot be negative')
        self.sku = sku
        self.name = name
        self.category = category
        self.quantity = quantity
        self.reorder_level = reorder_level

    def sort_key(self):
        return (self.category, -self.quantity, self.name)

    def __eq__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sort_key() == other.sort_key()

    def __lt__(self, other):
        if not isinstance(other, Product):
            return NotImplemented
        return self.sort_key() < other.sort_key()

    def __str__(self):
        return f'{self.sku} | {self.name} | {self.category} | Stock: {self.quantity}'


class Supplier:
    def __init__(self, supplier_id, name):
        self.supplier_id = supplier_id
        self.name = name

    def __str__(self):
        return f'{self.supplier_id} | {self.name}'


# Tasks 1 and 3: Inventory dictionary and recent stock movements
class Inventory:
    def __init__(self):
        self.products = {}
        self.activity = deque(maxlen=10)

    def add(self, product):
        if product.sku in self.products:
            raise ValueError('SKU already exists')
        self.products[product.sku] = product
        self.activity.append(f'ADD {product.sku}: +{product.quantity}')

    def search(self, sku):
        return self.products.get(sku)

    def update(self, sku, quantity):
        if quantity < 0:
            raise ValueError('Stock cannot be negative')
        product = self.products[sku]
        old = product.quantity
        product.quantity = quantity
        self.activity.append(f'UPDATE {sku}: {old} -> {quantity} ({quantity-old:+d})')

    def remove(self, sku):
        product = self.products.pop(sku)
        self.activity.append(f'REMOVE {sku}: -{product.quantity}')
        return product

    def low_stock(self):
        return [p for p in self.products.values() if p.quantity <= p.reorder_level]

    def sorted_products(self):
        return sorted(self.products.values(), key=lambda p: (p.category, -p.quantity, p.name))


# Task 4: Reusable generic repository
T = TypeVar('T')


class Repository(Generic[T]):
    def __init__(self):
        self.items: dict[str, T] = {}

    def add(self, key: str, item: T):
        if key in self.items:
            raise ValueError('Key already exists')
        self.items[key] = item

    def get(self, key: str):
        return self.items.get(key)

    def update(self, key: str, item: T):
        if key not in self.items:
            raise KeyError(key)
        self.items[key] = item

    def remove(self, key: str):
        return self.items.pop(key)

    def get_all(self):
        return list(self.items.values())


def main():
    inventory = Inventory()
    print('TASK 1 - INVENTORY OPERATIONS')
    for product in [Product('P101', 'Mouse', 'Electronics', 20),
                    Product('P102', 'Keyboard', 'Electronics', 20),
                    Product('P103', 'Monitor', 'Electronics', 3),
                    Product('P104', 'Rice', 'Grocery', 30),
                    Product('P105', 'Sugar', 'Grocery', 5),
                    Product('P106', 'Tea', 'Grocery', 12)]:
        inventory.add(product)
    print('Added 6 products')
    print('Search:', inventory.search('P101'))
    for quantity in [25, 22, 18, 21, 20]:
        inventory.update('P101', quantity)
    print('Updated:', inventory.search('P101'))
    print('Removed:', inventory.remove('P106'))
    print('Low-stock products:')
    for product in inventory.low_stock():
        print(product)

    print('\nTASK 2 - SORTING AND TOTAL ORDERING')
    ordered = inventory.sorted_products()
    for product in ordered:
        print(product)
    first, second = ordered[:2]
    print('First <= second:', first <= second)
    print('Second > first:', second > first)
    print('Natural sorting matches tuple-key sorting:',
          [p.sku for p in sorted(inventory.products.values())] == [p.sku for p in ordered])

    print('\nTASK 3 - LAST 10 STOCK MOVEMENTS')
    for movement in inventory.activity:
        print(movement)
    print('Log size:', len(inventory.activity))

    print('\nTASK 4 - GENERIC REPOSITORY')
    products = Repository[Product]()
    suppliers = Repository[Supplier]()
    products.add('P101', inventory.search('P101'))
    suppliers.add('S101', Supplier('S101', 'Tech Supplies'))
    suppliers.add('S102', Supplier('S102', 'Fresh Foods'))
    print('Product:', products.get('P101'))
    suppliers.update('S102', Supplier('S102', 'Fresh Foods Ltd'))
    print('Updated supplier:', suppliers.get('S102'))
    print('Removed supplier:', suppliers.remove('S101'))
    print('Remaining suppliers:', len(suppliers.get_all()))

    print('\nTASK 5 - INTEGER CACHING')
    a, b = int('100'), int('100')
    x, y = int('1000'), int('1000')
    print('100 == 100:', a == b)
    print('100 is 100:', a is b)
    print('1000 == 1000:', x == y)
    print('1000 is 1000:', x is y)
    print('== compares values; is compares object identity.')
    print('Integer caching depends on the Python implementation.')


if __name__ == '__main__':
    main()
