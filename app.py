from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

# --- Database Config ---
# SQLite (default)
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///tasks.db"


app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Model ---
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    is_done = db.Column(db.Boolean, default=False)
    due_date = db.Column(db.Date, nullable=False)

# --- Home Page: List Tasks ---
@app.route('/')
def index():
    tasks = Task.query.order_by(Task.due_date).all()
    return render_template('index.html', tasks=tasks)

# --- Add Task ---
@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form['title']
        due_date = request.form['due_date']

        new_task = Task(title=title, due_date=datetime.strptime(due_date, '%Y-%m-%d'))
        db.session.add(new_task)
        db.session.commit()
        flash("Task added successfully!", "success")
        return redirect(url_for('index'))

    return render_template('add_task.html')

# --- Toggle Task Status ---
@app.route('/toggle/<int:id>')
def toggle_task(id):
    task = Task.query.get_or_404(id)
    task.is_done = not task.is_done
    db.session.commit()
    flash("Task updated!", "info")
    return redirect(url_for('index'))

# --- Delete Completed Tasks ---
@app.route('/delete_completed')
def delete_completed():
    completed_tasks = Task.query.filter_by(is_done=True).all()
    for task in completed_tasks:
        db.session.delete(task)
    db.session.commit()
    flash("Completed tasks deleted!", "danger")
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context():
     db.create_all()
    app.run(debug=True)
