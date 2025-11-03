# -*- coding: utf-8 -*-
from odoo import models, fields, api, tools

class HrAttendanceDelayReport(models.Model):
    """
    A read-only model (database view) to compute and display attendance delays.
    """
    _name = 'hr.attendance.delay.report'
    _description = 'Delay Attendance Report'
    _auto = False  # This model is a read-only view

    employee_id = fields.Many2one('hr.employee', string="Employee", readonly=True)
    check_in_date = fields.Date(string="Date", readonly=True)
    scheduled_start_time = fields.Float(string="Scheduled Start", readonly=True)
    actual_check_in = fields.Datetime(string="Actual Check-in", readonly=True)
    delay_minutes = fields.Integer(string="Delay (Minutes)", readonly=True)

    def _query(self):
        """
        Constructs the SQL query to generate the report data.
        """
        # We need to find the correct start time for each employee on the day of their attendance.
        # This requires joining the attendance with the employee's calendar, and then the calendar's attendance rules.
        # We match the day of the week to get the correct scheduled time.
        query = """
            SELECT
                att.id as id,
                emp.id as employee_id,
                att.check_in::date as check_in_date,
                att.check_in as actual_check_in,
                
                -- scheduled_start_time: Get the hour from the resource_calendar_attendance
                rca.hour_from as scheduled_start_time,

                -- delay_minutes: Calculate the difference in minutes between actual and scheduled time
                EXTRACT(EPOCH FROM (att.check_in - (att.check_in::date + rca.hour_from * interval '1 hour')))/60 AS delay_minutes

            FROM
                hr_attendance att
            
            LEFT JOIN
                hr_employee emp ON att.employee_id = emp.id
            LEFT JOIN
                resource_calendar cal ON emp.resource_calendar_id = cal.id
            LEFT JOIN
                resource_calendar_attendance rca ON cal.id = rca.calendar_id
            
            WHERE
                -- Match the day of the week from the check-in with the day of the week in the schedule
                -- CAST(EXTRACT(ISODOW FROM att.check_in) AS TEXT) matches the selection field for 'dayofweek' in Odoo
                rca.dayofweek = CAST(EXTRACT(ISODOW FROM att.check_in) - 1 AS TEXT)
                
                -- Ensure we only consider attendances where the check-in time is later than the scheduled start time
                AND att.check_in > (att.check_in::date + rca.hour_from * interval '1 hour')
        """
        return query

    def init(self):
        """
        Creates the database view for the model.
        """
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                %s
            )
        """ % (self._table, self._query()))
