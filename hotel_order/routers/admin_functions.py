from models import (
    Employee, Category, Unit, Dish
)


def get_employee_obj(db, id):
    return db.get(Employee, id)


def delete_object(db, obj):
    db.delete(obj)
    db.commit()


def get_employees(db):
    return db.query(Employee).all()


def get_all_categories(db):
    return db.query(Category).all()


def get_all_units(db):
    return db.query(Unit).all()


def get_all_dishes(db):
    return db.query(Dish).all()


def get_dish_obj_by_id(db, id):
    return db.get(Dish, id)
