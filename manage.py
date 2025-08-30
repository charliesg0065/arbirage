
import click
from app import create_app
from app.database import db
from app.models import User, Role
from werkzeug.security import generate_password_hash

app = create_app()

@app.cli.command("init-db")
def init_db():
    click.echo("Initializing DB...")
    with app.app_context():
        db.create_all()
        click.echo("Done.")

@app.cli.command("create-admin")
@click.option("--email", prompt=True)
@click.option("--password", prompt=True, hide_input=True, confirmation_prompt=True)
def create_admin(email, password):
    with app.app_context():
        if User.query.filter_by(email=email).first():
            click.echo("User exists")
            return
        u = User(email=email, password_hash=generate_password_hash(password), role=Role.ADMIN)
        db.session.add(u)
        db.session.commit()
        click.echo("Admin created")

@app.cli.command("run")
@click.option("--host", default=None)
@click.option("--port", default=None, type=int)
def run(host, port):
    host = host or app.config.get('HOST','0.0.0.0')
    port = port or int(app.config.get('PORT', 5000))
    app.run(host=host, port=port)

@app.cli.command("scheduler")
def scheduler():
    click.echo("Scheduler runs embedded with web app; nothing to do.")
