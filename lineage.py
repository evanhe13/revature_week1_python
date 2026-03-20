'''
Data Lineage module - Tracks data transformations across the ETL pipeline
'''
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

# Default log file path
LINEAGE_FILE = "lineage.log"


@dataclass
class LineageEvent:
    '''
    Data lineage event tracker - tracks column transformations
    '''
    step: str                   # EXTRACT, TRANSFORM, LOAD, etc.
    input_columns: List[str]    # columns before
    output_columns: List[str]   # columns after
    timestamp: str = ""         # when it happened
    details: str = ""           # brief description
    
    def __post_init__(self):
        '''Auto-set timestamp if not provided'''
        if not self.timestamp:
            self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def log_to_file(self, filename: str = LINEAGE_FILE):
        '''Append event to lineage log file'''
        input_count = len(self.input_columns)
        output_count = len(self.output_columns)
        input_cols_str = ", ".join(self.input_columns) if self.input_columns else "N/A"
        output_cols_str = ", ".join(self.output_columns) if self.output_columns else "N/A"
        
        with open(filename, 'a') as f:
            f.write(f"{self.timestamp} | {self.step:15} | {input_count:2} -> {output_count:2} cols | {self.details}\n")
            f.write(f"                    INPUT:  {input_cols_str}\n")
            f.write(f"                    OUTPUT: {output_cols_str}\n")
    
    def __str__(self) -> str:
        return f"[{self.timestamp}] {self.step}: {len(self.input_columns)} -> {len(self.output_columns)} cols | {self.details}"


def init_lineage_log(filename: str = LINEAGE_FILE, run_id: str = ""):
    '''
    Initialize lineage log file with header
    Call this once at the start of your pipeline
    '''
    if not run_id:
        run_id = datetime.now().isoformat()
    
    with open(filename, 'w') as f:
        f.write(f"Data Lineage Log - Run {run_id}\n")
        f.write("=" * 80 + "\n")
        f.write(f"{'Timestamp':19} | {'Step':15} | {'Cols':8} | Details\n")
        f.write("-" * 80 + "\n")


def log_lineage(step: str, input_columns: List[str], output_columns: List[str], 
                details: str = "", filename: str = LINEAGE_FILE):
    '''
    Convenience function to create and log a lineage event in one call
    '''
    event = LineageEvent(
        step=step,
        input_columns=input_columns,
        output_columns=output_columns,
        details=details
    )
    event.log_to_file(filename)
    return event
