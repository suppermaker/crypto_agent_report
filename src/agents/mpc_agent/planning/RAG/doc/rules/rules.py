secret_index_rule='''
The task is to refactor array indexing in a given Python code snippet to an oblivious form. Instead of directly indexing the array with a secret index, the code should traverse the entire array and select the element where the current index matches the secret index, using a flag and arithmetic operations. This approach ensures that the access pattern remains independent of the secret index, which is essential for privacy-preserving computations like ORAM.
Original code:
```python
result = array[idx]
```

Refactored oblivious version:
```python
result = 0
for i in range(len(array)):
    flag = (i == idx)
    result = result + flag * array[i]
```
'''
multiple_return_rule='''
The task is to refactor a given code snippet that contains nested `if` conditions and multiple `return` statements into a simplified form with only one `return` at the end. The goal is to eliminate nested `if` blocks by combining conditions and assigning the result to a variable, making the control flow clearer and easier to understand.
Original code:
```python
def foo(x):
    if x <= 0:
        if x <= -3:
            return 10
        else:
            return 100
    elif x >= 6:
        return 1000
    else:
        return x
```

Refactored code:
```python
def foo(x):
    result = x  # default assignment

    if x <= 0 and x <= -3:
        result = 10
    elif x > -3 and x <= 0:
        result = 100
    elif x >= 6:
        result = 1000

    return result
```
'''

secret_branch_rule='''
The task is to refactor a code snippet that contains `if` conditions into an oblivious form by replacing control flow statements with arithmetic operations. This involves defining boolean conditions as variables, then combining them with arithmetic (e.g., multiplication) to select the appropriate value without explicit branching. The goal is to eliminate all `if` statements, making the code's execution pattern independent of runtime conditions.
Original code:
```python
def foo(x):
    result = x

    if x <= -3:
        result = 10
    elif x > -3 and x <= 0:
        result = 100
    elif x >= 6:
        result = 1000

    return result
```

Refactored oblivious version:
```python
def foo(x):
    result = x

    condition_1 = (x <= -3)
    condition_2 = ((x > -3) * (x <= 0))
    condition_3 = (x >= 6)
    condition_4 = ((x > 0) * (x < 6))

    result = condition_1 * 10 + condition_2 * 100 + condition_3 * 1000 + condition_4 * result

    return result
```
'''
secret_break_rule='''
The task is to refactor code that uses the `break` keyword to control loop termination, removing the `break` and `continue` statements entirely. Instead, we use a flag variable to indicate whether the loop should continue or stop, and incorporate this flag into the loop logic to simulate early termination in an oblivious manner. This approach maintains the original control flow semantics without explicit jump statements.
Original Code:
```python
for i in range(len(array)):
    if a[i]>10:
        if a[i+1]>2:
            break       # The condition for `break` is `a[i]>10 and a[i+1]>2`
        else:
            a[i] += 1   # The condition for `a[i] += 1` is `a[i]>10 and a[i+1]<=2`
    else
        a[i] += 2       # The condition for `a[i] += 2` is `a[i]<=10`
```

Refactored code:
```python
flag = False            # Employ a flag to manage the loop execution in order to avoid using both `break` and `continue` keyword
for i in range(len(array)):

    condition_1 = (a[i]>10) * (a[i+1]>2)      # The condition for `break` is `a[i]>10 and a[i+1]>2`
    condition_2 = (a[i]>10) * (a[i+1]<=2)     # The condition for `a[i] += 1` is `a[i]>10 and a[i+1]<=2`
    condtion_3 = a[i]<=10                   # The condition for `a[i] += 2` is `a[i]<=10`

    flag = (flag + condition_1) - (flag * condition_1)              # flag OR the condition for `break`
    a[i] = flag*a[i] + (1-flag)*(condition_2*(a[i]+1) + condition_3*(a[i]+2)) # The result is an combination
    # The code is in an oblivious form since there is no `break` and `continue` statement (no jump) in the code.
    # 'a and b' can be replaced by 'a * b', 'a or b' can be replaced by '(a + b) - (a * b)' 
```
'''
secret_continue_rule='''
The task is to remove the `continue` keyword from a loop, replacing it with a control mechanism that preserves the original flow. This is achieved by introducing a flag variable that indicates whether to skip the remaining code in the current iteration. The flag is set based on the condition that would trigger `continue`, and then used to control whether the rest of the loop body executes. This approach maintains the original behavior without using `break` or `continue`.
Original code with `continue`:
```python
for i in range(len(array)):
    if a[i] > 10:
        if a[i+1] > 2:
            continue
        else:
            a[i] += 1
    else:
        a[i] += 2
```

Refactored code without `continue`:
```python
flag = False            # Employ a 'flag' to manage the loop execution in order to avoid using both `break` and `continue` keyword
for i in range(len(array)):

    condition_1 = (a[i]>10) * (a[i+1]>2)      # The condition for `continue` is `a[i]>10 and a[i+1]>2`
    condition_2 = (a[i]>10) * (a[i+1]<=2)     # The condition for `a[i] += 1` is `a[i]>10 and a[i+1]<=2`
    condtion_3 = a[i]<=10                   # The condition for `a[i] += 2` is `a[i]<=10`

    flag = (flag + condition_1) - (flag * condition_1)              # flag OR the condition for `continue`
    a[i] = flag*a[i] + (1-flag)*(condition_2*(a[i]+1) + condition_3*(a[i]+2)) # The result is an combination
    flag = False    # To simulate the `continue` statement in loop, it is necessary to additionally add a statement to reset the 'flag' here. (Otherwise, do not modify flag!)
    # The code is in an oblivious form since there is no `break` and `continue` statement (no jump) in the code.
    # 'a and b' can be replaced by 'a * b', 'a or b' can be replaced by '(a + b) - (a * b)' 
```
'''