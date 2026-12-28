# Week 2 Report: Arnav Khobragade (Arnavvv27)


## Setup
- Laptop OS (and WSL or Colab?): Windows 11 with WSL2 (Ubuntu 24.04LTS)
- Ollama model I used: None (tools-only mode)

## Task 1: Running code safely
1. What I tried first: I started by implementing check_syntax() for Python and C++ by using compile() and g++ compiler for syntax checking. Then I worked on classify() and run_code()
2. What went wrong or confused me: At first, I was confused about understanding negative return codes and signal and handling. It was due to different termination signals which corresponds to different execution verdicts.
3. What I did about it (docs, a friend, AI): I referred to the provided docstrings and task instructioms. i asked AI to help me understand regular expressions, subprocesses and exception handling. Also all 15 mandatory tests passed in 2.87 seconds.
4. One thing I understand now: i now understand difference between successful execution and logical correctness and why is it important when executing student submiited code.

## Task 2: The bug set
1. What I tried first:
2. What went wrong or confused me: 
3. What I did about it (docs, a friend, AI): 
4. One thing I understand now:
## Task 3: The stress tester
1. What I tried first: I started by implementing stress_test() to generate random test cases and compare student's output with brute force solution. then i worked on shrink() to reduce the size of failing test cases while retaining the error.
2. What went wrong or confused me: when i was implementing shrink(), i wrote tires instead of tires, which resulted in a NameError. i also made the same mistake in the while loop condition by using tires instead of tries.
3. What I did about it (docs, a friend, AI): i used the pytest error traceback and asked Ai to help me find the typo and issue. after correcting thr mistakes, i reran the mandatory tests
4. One thing I understand now: i now understand how stress testing identify hidden logical errors and how shrinking makes debuuging easier by reducing complex failing input to a simpler one that still produces the same error.


## Task 4: The speed checker
1. What I tried first: initially i measured execution time for increasing input sizes and recording the fastest run.
2. What went wrong or confused me: understanding logarithmic slopes estimate time complexity was confusing 
3. What I did about it (docs, a friend, AI): 	Studied the logarithmic relationship and used NumPy's polyfit() to estimate growth.
4. One thing I understand now: Doubling the input approximately doubles execution time for linear algorithms and quadruples it for quadratic algorithms.

## Task 5: The tutor's brain
1. What I tried first: 	Parsing JSON responses, implementing the agent loop and composing replies.
2. What went wrong or confused me: i did an indentation error while implementing run_agent().
3. What I did about it (docs, a friend, AI): examined the code, corrected the indentation and then reran the tests
4. One thing I understand now: i am understanding How evidence-based tool calling prevents unsupported bug claims and how fallback mode works without an LLM.

## Task 6: Measuring the tutor
1. What I tried first: initially i verified failing inputs and classified tutor outcomes.
2. What went wrong or confused me: i used .output instead of .stdout and incorrectly handled None during leak detection.
3. What I did about it (docs, a friend, AI): i Checked the RunResult attributes and corrected the Boolean conditions using pytest feedback.
4. One thing I understand now: i understood Why detection rate and false alarm rate must be considered together.
