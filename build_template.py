"""Build the sandbox template once: Python 3.12 + boto3. No Docker needed."""
from novita_sandbox import Template

from auditor import config

template = Template().from_python_image("3.12").pip_install(["boto3"])
info = Template.build(template, alias=config.TEMPLATE_ALIAS, cpu_count=2, memory_mb=2048,
                      on_build_logs=lambda e: print(e), api_key=config.NOVITA_API_KEY)
print("template ready:", info)
