"""Dagster schedule contract tests."""
from dagster import DefaultScheduleStatus
from metricguard.orchestration import daily_schedule, defs, metricguard_daily_pipeline


def test_daily_schedule_is_0807_asia_kolkata():
    assert daily_schedule.cron_schedule == "7 8 * * *"
    assert daily_schedule.execution_timezone == "Asia/Kolkata"
    assert daily_schedule.name == "metricguard_daily_0807"


def test_daily_schedule_is_enabled_by_default():
    assert daily_schedule.default_status == DefaultScheduleStatus.RUNNING


def test_daily_pipeline_is_registered_in_definitions():
    assert metricguard_daily_pipeline.name == "metricguard_daily_pipeline"
    assert defs.get_job_def("metricguard_daily_pipeline") is metricguard_daily_pipeline
    assert defs.get_schedule_def("metricguard_daily_0807") is daily_schedule
