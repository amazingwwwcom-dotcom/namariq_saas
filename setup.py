from pathlib import Path

from setuptools import find_packages, setup

readme = Path(__file__).with_name("README.md").read_text(encoding="utf-8")

setup(
    name="namariq_saas",
    version="0.1.0",
    description="SaaS tenant and subscription control plane for Frappe",
    long_description=readme,
    long_description_content_type="text/markdown",
    author="Namariq",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=[],
)
