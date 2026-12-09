import copy
import logging

class EscapeNewlinesFormatter(logging.Formatter):
    def format(self, record):
        record = copy.copy(record)
        record.msg = record.getMessage().replace("\r", r"\r").replace("\n", r"\n")
        record.args = ()
        return super().format(record)
    