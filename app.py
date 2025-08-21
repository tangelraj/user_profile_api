from flask import Flask, request, render_template
from flask_restful import Resource, Api
from werkzeug.exceptions import NotFound

app = Flask(__name__)
api = Api(app)

# In-memory store
users = {}
user_counter = 1


# ---------------- RESTful Resources ----------------
class UserList(Resource):
    def get(self):
        return {"users": list(users.values())}, 200

    def post(self):
        global user_counter
        data = request.get_json()

        if not data or "name" not in data or "email" not in data:
            return {"error": "Missing 'name' or 'email'"}, 400

        new_user = {
            "id": user_counter,
            "name": data["name"],
            "email": data["email"]
        }
        users[user_counter] = new_user
        user_counter += 1

        return new_user, 201


class User(Resource):
    def get(self, id):
        user = users.get(id)
        if not user:
            raise NotFound("User not found")
        return user, 200

    def put(self, id):
        user = users.get(id)
        if not user:
            raise NotFound("User not found")

        data = request.get_json()
        user["name"] = data.get("name", user["name"])
        user["email"] = data.get("email", user["email"])
        users[id] = user
        return user, 200

    def delete(self, id):
        if id not in users:
            raise NotFound("User not found")
        del users[id]
        return {"message": f"User {id} deleted"}, 200


# ---------------- Template Routes ----------------
@app.route("/")
def home():
    return render_template("index.html", users=list(users.values()))


# Register API routes
api.add_resource(UserList, "/users")
api.add_resource(User, "/users/<int:id>")

if __name__ == "__main__":
    app.run(debug=True)
