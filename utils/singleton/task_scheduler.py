from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger


class TaskScheduler:
    def __init__(self, scheduler=BackgroundScheduler()):
        self.scheduler = scheduler
        self.trigger = None

    def run(self):
        self.scheduler.start()

    def destroy(self):
        self.scheduler.shutdown()

    def add_job(self, task, trigger):
        """
        Adds a job to the scheduler.

        :param task: a function to be executed
        :type task: function
        :param trigger: a trigger
        :type trigger: trigger
        :return: None
        """
        self.scheduler.add_job(task, trigger)

    def add_multiple_jobs(self, jobs=[]):
        """
        Adds multiple jobs to the scheduler.

        :param jobs: a list of a job
        :type jobs: list
        :param job: a tuple of (task, trigger)
        :type job: tuple
        :return: None
        """
        for job in jobs:
            self.scheduler.add_job(*job)
