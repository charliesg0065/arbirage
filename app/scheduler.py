
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from flask import current_app
from .strategy.funding_arbitrage import run_cycle
from .database import db
import atexit

_scheduler = None

def start_scheduler(app):
    global _scheduler
    if _scheduler:
        return _scheduler
    sched = BackgroundScheduler(timezone='UTC')
    cron = app.config.get('SCHEDULE_CRON','*/15 * * * *')
    trigger = CronTrigger.from_crontab(cron)
    sched.add_job(lambda: _cycle(app), trigger, id='funding-arb-cycle', replace_existing=True)
    sched.start()
    atexit.register(lambda: sched.shutdown(wait=False))
    _scheduler = sched
    return sched

def _cycle(app):
    with app.app_context():
        try:
            run_cycle()
            db.session.commit()
        except Exception as e:
            current_app.logger.exception("Scheduler cycle error: %s", e)
            db.session.rollback()
