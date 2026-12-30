# Midterm report

- **Name:** Arnav Khobragade
- **Roll Number:** 25B0054
- **Improvement Option:** Not attempted


## 1. How my tutor answered one doubt

For hidden-03, the student was facing a runtime error while finding the first occurrence of an element in a sorted array. My tutor then first checked syntax and then executed the sample test cases using the sandbox. The sample array was [1, 2, 4]. When searching for 5, the expected output was -1, but the program encountered an IndexError on line 10. The tutor found the error. He then asked a guiding question so that the student could check the variable values at that particular line. This whole process took about 0.05 seconds in tools-only mode.
Tutor's actual response:
```
What I found:
On the sample input
3 5
1 2 4
the expected output is '-1', but your code ended with RE:
line 10: IndexError: list index out of range.

A question to think about:
Look at the error and the line it points to. What values
do the variables on that line have for this input?

To read: Suffix Array > Applications > Finding a substring
in a string; Suffix Automaton > Applications > First
occurrence position
```

## 2. One weakness I saw in my tutor and what I would change

While going through the results of hidden-03, I noticed that the recommended reading material was not relevant to the problem, even though my tutor correctly identified the runtime error. The problem involved binary search, but the tutor suggested material related to suffix arrays and suffix automata. This might be due to overlapping keywords such as "first occurrence". To improve this, I would include the algorithm name and the type of error in the search query to get more relevant material.

**Current performance as a baseline:**

- Bug detection rate: 87.5% (7/8)
- False alarms: 0/2
- Answer leakage: 0/10
- Average execution time: 6.6 seconds

## 3. One failure I could not fix

While evaluating hidden-10, my tutor correctly identified a syntax error on line 9, where an opening parenthesis was never closed. However, since the program could not execute, the tutor was unable to check its underlying logic. As I was using tools-only mode, the tutor could not automatically repair the syntax error and proceed with further testing. Also, the logical error remained undetected, making this the only buggy submission missed during the hidden evaluation.

## 4. What I would try next

I would try to improve how my tutor handles programs containing both syntax and logical errors. I would also try to implement a syntax repair mechanism that only modifies the lines where syntax errors are detected. Once the repaired code compiles successfully, the tutor could perform stress testing to identify any underlying logical errors. Then I would compare the bug detection rate, false alarm rate and average execution time before and after implementing it on the same set of test cases.
