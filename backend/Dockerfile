FROM python:3.12

WORKDIR /src

RUN pip install poetry

COPY . .

RUN poetry config virtualenvs.create false
RUN poetry install --only main --no-root

CMD ["poetry", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]