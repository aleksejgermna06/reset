import logging
from datetime import datetime

from app import db
from app.celery_app import celery
from app.ml.correction_model import save_correction_model, train_correction_model
from app.models.ml_training_example import MlTrainingExample

logger = logging.getLogger(__name__)


@celery.task(name="ml.retrain_corrections")
def retrain_correction_model():
    """
    Weekly retraining based on expert-confirmed cases.

    This trains a lightweight correction layer over the base CNN predictions,
    so we can improve production behavior without replacing the base model file.
    """
    examples = MlTrainingExample.query.order_by(MlTrainingExample.created_at.desc()).all()
    payload = train_correction_model([ex.to_dict() for ex in examples], min_support=1)
    model_path = save_correction_model(payload)

    now = datetime.utcnow()
    MlTrainingExample.query.filter(MlTrainingExample.trained_at.is_(None)).update(
        {"trained_at": now},
        synchronize_session=False,
    )
    db.session.commit()

    result = {
        "status": "ok",
        "examples_count": payload.get("examples_count", 0),
        "model_path": model_path,
        "trained_at": now.isoformat(),
    }
    logger.info("ML correction retraining completed: %s", result)
    return result

