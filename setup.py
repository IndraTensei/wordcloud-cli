from setuptools import setup, find_packages

setup(
    name="wordcloud-cli",
    version="1.1.0",
    description="Beautiful ASCII word clouds in your terminal",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="IndraTensei",
    url="https://github.com/IndraTensei/wordcloud-cli",
    py_modules=["wordcloud_cli"],
    python_requires=">=3.10",
    entry_points={
        "console_scripts": [
            "wordcloud-cli=wordcloud_cli:main",
        ],
    },
    classifiers=[
        "Environment :: Console",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Utilities",
    ],
)
