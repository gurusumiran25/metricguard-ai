"""Dagster daily generate → ingest → dbt → trust pipeline."""
from datetime import datetime\nfrom zoneinfo import ZoneInfo
import os,subprocess
from pathlib import Path
from dagster import Definitions,ScheduleDefinition,job,op
from metricguard.generator import generate_batch
from metricguard.database import ingest_batch
from metricguard.trust import evaluate_batch
@op
def generate_daily_batch(context):
 batch=generate_batch(datetime.now(ZoneInfo("Asia/Kolkata")).date(),"clean",seed=int(os.getenv("METRICGUARD_SEED","42")),sessions=120)
 context.log.info(f"Generated {len(batch['orders'])} orders for {date.today()}")
 return batch
@op
def ingest_daily_batch(batch):
 result=ingest_batch(batch); return result["batch_id"]
@op
def transform_daily_batch(batch_id):
 project=str(Path(__file__).resolve().parents[1]/"analytics"/"dbt")
 subprocess.run(["dbt","build","--project-dir",project,"--profiles-dir",project],check=True)
 return batch_id
@op
def evaluate_daily_batch(context,batch_id):
 result=evaluate_batch(batch_id); context.log.info(f"Trust {result['trust_state']} ({result['trust_score']})")
 return result
@job
def metricguard_daily_pipeline():
 evaluate_daily_batch(transform_daily_batch(ingest_daily_batch(generate_daily_batch())))
daily_schedule=ScheduleDefinition(job=metricguard_daily_pipeline,cron_schedule="7 8 * * *",
 execution_timezone="Asia/Kolkata",name="metricguard_daily_0807")
defs=Definitions(jobs=[metricguard_daily_pipeline],schedules=[daily_schedule])
