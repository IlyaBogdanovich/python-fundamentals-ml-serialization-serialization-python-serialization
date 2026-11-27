import json
import jsonschema
from jsonschema import validate
import csv


class DepartmentName(Exception):
    pass


class InvalidInstanceError(Exception):
    pass


student_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
            "department_id": {"type": "integer"},
        },
        "required": ["name", "department_id"],
    },
}

department_schema = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "integer"},
            "name": {"type": "string"},
        },
        "required": ["id", "name"],
    },
}


def validate_json(data, schema):
    try:
        validate(instance=data, schema=schema)
    except jsonschema.exceptions.ValidationError:
        return False
    return True


def user_with_department(csv_file, user_json, department_json):
    with open(user_json, "r", encoding="utf-8") as u_file:
        users = json.load(u_file)

    if not validate_json(users, student_schema):
        raise InvalidInstanceError("Error in user schema")

    with open(department_json, "r", encoding="utf-8") as d_file:
        departments = json.load(d_file)

    if not validate_json(departments, department_schema):
        raise InvalidInstanceError("Error in department schema")

    department_map = {dept["id"]: dept["name"] for dept in departments}

    rows = []
    for user in users:
        dept_id = user["department_id"]
        if dept_id not in department_map:
            raise DepartmentName(f"Department with id {dept_id} doesn't exist")
        rows.append([user["name"], department_map[dept_id]])

    with open(csv_file, "w", newline="", encoding="utf-8") as out_file:
        writer = csv.writer(out_file)
        writer.writerow(["name", "department"])
        writer.writerows(rows)