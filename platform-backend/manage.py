#!/usr/bin/env python
import os
import sys


def main():
    if sys.argv[1:2] == ['test']:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus.test_settings')
    else:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nexus.settings')
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
