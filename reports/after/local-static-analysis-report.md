# Фактический отчёт по ДЗ 6

Среда: Darwin (arm64)

~~~text
Python 3.12.14
java version "17.0.12" 2024-07-16 LTS
Java(TM) SE Runtime Environment (build 17.0.12+8-LTS-286)
Java HotSpot(TM) 64-Bit Server VM (build 17.0.12+8-LTS-286, mixed mode, sharing)
~~~

## 1. Black

~~~text
$ black --check --diff src tests 
All done! ✨ 🍰 ✨
16 files would be left unchanged.

~~~

Код возврата: **0**

## 2. Flake8

~~~text
$ flake8 src --extend-ignore=CCR001 

~~~

Код возврата: **0**

## 3. Когнитивная сложность

~~~text
$ flake8 src --select=CCR001 --max-cognitive-complexity=7 

~~~

Код возврата: **0**

## 4. Pyrefly

~~~text
$ pyrefly check --config pyrefly.toml 
 INFO Checking project configured at `pyrefly.toml`
 INFO 0 errors

~~~

Код возврата: **0**

## 5. Vulture

~~~text
$ vulture src vulture_whitelist.py 

~~~

Код возврата: **0**

## 6. Bandit

~~~text
$ bandit -r src 
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.14
Run started:2026-12-06 23:50:23.411542+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 543
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 3

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

~~~

Код возврата: **0**

## 7. Pytest

~~~text
$ python -m pytest -q 
........................................................................ [100%]
72 passed in 5.69s

~~~

Код возврата: **0**
