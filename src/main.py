import click
import colorama
import jinja2
import numpy as np
import pandas as pd
import requests
import yaml
from dateutil import parser as date_parser
from pydantic import BaseModel
from rich.console import Console
from tabulate import tabulate


class Student(BaseModel):
    name: str
    grades: list[int]
    born: str


@click.command()
@click.option("--name", default="John", help="Student name.")
def main(name: str) -> None:
    colorama.just_fix_windows_console()
    console = Console()

    student = Student(name=name, grades=[4, 5, 3, 5], born="2004-03-15")
    born = date_parser.parse(student.born)
    average = float(np.mean(student.grades))

    df = pd.DataFrame({"subject": ["Programming", "Algorithms", "Databases", "Operating Systems"], "grade": student.grades})
    print(tabulate(df, headers="keys", tablefmt="github", showindex=False))

    report = jinja2.Template("{{ s.name }} (born {{ year }}) has an average grade of {{ avg }}").render(
        s=student, year=born.year, avg=average
    )
    console.print(f"[bold green]{report}[/]")

    print(yaml.safe_dump(student.model_dump(), allow_unicode=True))

    req = requests.Request("GET", "https://pypi.org/pypi/pydantic/json").prepare()
    print(colorama.Fore.CYAN + f"Prepared request: {req.method} {req.url}" + colorama.Style.RESET_ALL)


if __name__ == "__main__":
    main()
