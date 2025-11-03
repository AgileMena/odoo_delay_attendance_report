# -*- coding: utf-8 -*-
{
    'name': 'Delay Attendance Report',
    'version': '1.0',
    'summary': 'Generates a monthly report of employee attendance delays.',
    'description': """
        This module adds a new report to the Payroll application that allows HR Managers
        to view a list of all attendance records where an employee checked in late.
        The report is filterable by date and provides details on the delay in minutes.
    """,
    'author': 's3eedah for ibraheem',
    'category': 'Human Resources/Payroll',
    'depends': ['hr_payroll', 'hr_attendance'],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_attendance_delay_report_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
