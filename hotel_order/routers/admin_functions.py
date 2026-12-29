from models import Employee


def get_employee_obj(db, id):
    return db.get(Employee, id)


def delete_object(db, obj):
    db.delete(obj)
    db.commit()


def get_employees(db):
    return db.query(Employee).all()
