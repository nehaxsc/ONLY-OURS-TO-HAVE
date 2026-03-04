from flask import Flask, render_template_string, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
import random
import string

app = Flask(__name__)
app.secret_key = "ONLY OURS TO HAVE"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
db = SQLAlchemy(app)

# Database Model
class Page(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)

with app.app_context():
    db.create_all()

# Quotes
quotes = [
    "She believed she could, so she did 💜",
    "Butterflies can’t see their wings, but the world can 🦋",
    "Stay soft, stay strong 🌸",
    "You are magic, don’t ever forget that ✨",
    "Sisters are different flowers from the same garden 💕"
]

# Generate Dynamic Code
def generate_code():
    return ''.join(random.choices(string.digits, k=4))


template = """
<!DOCTYPE html>
<html>
<head>
<title>Secret Diary</title>

{% if page_type == "quote" %}
<meta http-equiv="refresh" content="3;url=/diary" />
{% endif %}

<style>
body {
    background: linear-gradient(to bottom right, #e6ccff, #f9e6ff);
    font-family: Arial;
    text-align: center;
}

.container {
    width: 60%;
    margin: auto;
    background: #f3e6ff;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 0 20px #cc99ff;
}

textarea {
    width: 100%;
    height: 300px;
    border: 2px solid #cc99ff;
    border-radius: 10px;
    padding: 10px;
    font-size: 18px;
    background-image: repeating-linear-gradient(white, white 28px, #e6ccff 29px);
}

button {
    background: #cc99ff;
    border: none;
    padding: 10px 20px;
    margin: 5px;
    border-radius: 10px;
    cursor: pointer;
}
</style>
</head>
<body>

<div class="container">

{% if page_type == "lock" %}
    <h2>Enter Secret Code 💜</h2>
    <form method="POST">
        <input type="password" name="code" required>
        <button type="submit">Unlock</button>
    </form>
    <p style="color:red;">{{ error }}</p>

{% elif page_type == "quote" %}
    <h2>✨ Unlocking... ✨</h2>
    <h3>{{ quote }}</h3>
    <p>Opening your diary in 3 seconds 💜</p>

{% elif page_type == "diary" %}

    {% if sister_message %}
        <h3>💖 Sister Appreciating Mode Activated 💖</h3>
        <p>You are the most amazing sister ever 💜</p>
    {% endif %}

    <h2>Secret Diary</h2>

    <form method="POST" action="/save/{{page.id}}">
        <textarea name="content">{{page.content}}</textarea>
        <br>
        <button type="submit">Save</button>
    </form>

    <br>
    <a href="/prev/{{page.id}}"><button>Previous</button></a>
    <a href="/next/{{page.id}}"><button>Next</button></a>

{% endif %}

</div>
</body>
</html>
"""
# LOCK PAGE
@app.route("/", methods=["GET", "POST"])
def lock():
    error = ""

    # Generate new code when session starts
    if "dynamic_code" not in session:
        session["dynamic_code"] = generate_code()

    if request.method == "POST":
        code = request.form.get("code")

        if code == "0502":
            session["unlocked"] = True
            session["sister"] = True
            return redirect(url_for("quote_page"))

        elif code == "1303":
            session["unlocked"] = True
            session["sister"] = False
            return redirect(url_for("quote_page"))

        elif code == session.get("dynamic_code"):
            session["unlocked"] = True
            session["sister"] = False
            return redirect(url_for("quote_page"))

        else:
            error = "Wrong Code!"

    return render_template_string(template,
                                  page_type="lock",
                                  error=error)


# QUOTE PAGE (PROTECTED)
@app.route("/quote")
def quote_page():
    if not session.get("unlocked"):
        return redirect(url_for("lock"))

    quote = random.choice(quotes)
    return render_template_string(template,
                                  page_type="quote",
                                  quote=quote)


# DIARY PAGE (PROTECTED)
@app.route("/diary")
def diary():
    if not session.get("unlocked"):
        return redirect(url_for("lock"))

    page = Page.query.first()
    if not page:
        page = Page(content="")
        db.session.add(page)
        db.session.commit()

    return render_template_string(template,
                                  page_type="diary",
                                  sister_message=session.get("sister", False),
                                  page=page)


@app.route("/save/<int:id>", methods=["POST"])
def save(id):
    if not session.get("unlocked"):
        return redirect(url_for("lock"))

    page = Page.query.get(id)
    page.content = request.form.get("content")
    db.session.commit()
    return redirect(url_for("diary"))


@app.route("/next/<int:id>")
def next_page(id):
    if not session.get("unlocked"):
        return redirect(url_for("lock"))

    page = Page.query.filter(Page.id > id).first()
    if not page:
        page = Page(content="")
        db.session.add(page)
        db.session.commit()

    return render_template_string(template,
                                  page_type="diary",
                                  sister_message=session.get("sister", False),
                                  page=page)


@app.route("/prev/<int:id>")
def prev_page(id):
    if not session.get("unlocked"):
        return redirect(url_for("lock"))

    page = Page.query.filter(Page.id < id).order_by(Page.id.desc()).first()
    if not page:
        page = Page.query.get(id)

    return render_template_string(template,
                                  page_type="diary",
                                  sister_message=session.get("sister", False),
                                  page=page)


if __name__ == "__main__":
    app.run(debug=True)