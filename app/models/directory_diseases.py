from app import db


class DirectoryDisease(db.Model):
    __tablename__ = "directory_diseases"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=False)
    symptoms = db.Column(db.Text, nullable=False)
    treatment_general = db.Column(db.Text, nullable=False)
