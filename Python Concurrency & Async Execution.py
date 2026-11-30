import time
import asyncio
import threading


"""
=============================================================================
Assignment: Python Concurrency & Async Execution
Instructions: Review the task requirements and objectives listed below.
=============================================================================
"""
# =============================================================================
# Task 1: Pure Synchronous Execution
# =============================================================================
"""
Objective: Understand execution blocking in synchronous programs.

Requirements:
- Create a function called: run_sync_tasks()
- Execute 8 tasks using: time.sleep()
- Each task must print: Start -> delay -> Finish
- Calculate the total execution time
- Each task starts only after the previous one finishes
- Execution is fully sequential
"""
def run_sync_tasks():
    start_time = time.perf_counter()
    for i in range(8):
        print(f"Task {i+1} Start")
        time.sleep(1)  
        print(f"Task {i+1} Finish")
    end_time = time.perf_counter()
    print(f"Total execution time: {end_time - start_time:.2f} seconds")





# =============================================================================
# Task 2: Async Sequential (Without gather)
# =============================================================================
"""
Objective: Understand that async does NOT automatically mean parallel.

Requirements:
- Use async functions
- Create an async task function
- Call tasks like this: await task() inside a loop
- Execution remains sequential
- Total execution time is similar to synchronous execution
"""
async def async_task(i):
    print(f"Async Task {i+1} Start")
    await asyncio.sleep(1)  
    print(f"Async Task {i+1} Finish")

async def run_async_sequential():
    start_time = time.perf_counter()
    for i in range(8):
        await async_task(i)
    end_time = time.perf_counter()
    print(f"Total execution time: {end_time - start_time:.2f} seconds")




# =============================================================================
# Task 3: Async Concurrent Using gather()
# =============================================================================
"""
Objective: Understand real concurrency using asyncio.

Requirements:
- Create a list of tasks
- Use: await asyncio.gather(...) to execute them
- All tasks start almost at the same time
- Execution time becomes significantly shorter
"""

async def run_async_concurrent():
    start_time = time.perf_counter()
    tasks = [async_task(i) for i in range(8)]
    await asyncio.gather(*tasks)
    end_time = time.perf_counter()
    print(f"Total execution time: {end_time - start_time:.2f} seconds")



# =============================================================================
# Task 4: Blocking CPU Inside Event Loop
# =============================================================================
"""
Objective: Understand why CPU-bound operations break async workflows.

Requirements:
- Create a function called: heavy_cpu_function() that contains a large loop or heavy computation
- Run it directly inside an async main function
- Other async tasks stop running
- Event loop becomes blocked
"""

def heavy_cpu_function():
    print("Heavy CPU Task Start")
    total = 0
    for i in range(10**7):  
        total += i*i
    print("Heavy CPU Task Finish")
    return total

async def ticker():
    for i in range(10):
        print(f"  tick {i}")
        await asyncio.sleep(0.1)

async def blocking():

    task = asyncio.create_task(ticker())
    await asyncio.sleep(0.3)
    heavy_cpu_function()
    await task





# =============================================================================
# Task 5: Yielding Inside Single Thread
# =============================================================================
"""
Objective: Understand cooperative multitasking.

Requirements:
- Inside a loop use: await asyncio.sleep(0)
- Event loop can switch between tasks
- Improved responsiveness
"""



async def heavy_cpu_yielding():

    print("Heavy CPU Task Start")
    total = 0

    for i in range(10**7):
        total += i * i
        if i % 100_000 == 0:
            await asyncio.sleep(0)

    print("Heavy CPU Task Finish")

    return total


async def yielding_tasks():

    task = asyncio.create_task(ticker())
    await heavy_cpu_yielding()
    await task



# =============================================================================
# Task 6: Using asyncio.to_thread()
# =============================================================================
"""
Objective: Solve blocking issues using threads.

Requirements:
- Run the heavy CPU function using: await asyncio.to_thread(...)
- Light async tasks continue running smoothly
- Event loop remains responsive
"""

async def run_to_thread():
    task = asyncio.create_task(ticker())
    await asyncio.sleep(0.1)
    await asyncio.to_thread(heavy_cpu_function)
    await task


    
    


# =============================================================================
# Task 7: Race Condition Simulation
# =============================================================================
"""
Objective: Understand thread synchronization and race conditions.

Requirements:
- Create a shared variable: shared counter = 0
- Run multiple threads modifying it
- Execute twice:
  * Without Lock
  * Using: threading.Lock()
- Different results between both cases
- Race condition problems without synchronization
"""

shared_counter = 0
lock = threading.Lock()
N_THREADS, N_INCREMENTS = 2, 1000



def increment_without_lock():

    global shared_counter

    for i in range(N_INCREMENTS):

        temp = shared_counter
        time.sleep(0)
        temp += 1
        shared_counter = temp 


def increment_with_lock():

    global shared_counter

    for i in range(N_INCREMENTS):
        with lock:
            temp = shared_counter
            time.sleep(0)
            temp += 1
            shared_counter = temp 

def run_race_condition_simulation(target):

    global shared_counter
    shared_counter = 0
    threads=[threading.Thread(target=target) for _ in range(N_THREADS)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return shared_counter







# =============================================================================
# Task 8: Async + Thread Synchronization Hybrid
# =============================================================================
"""
Objective: Combine async workflows with threads and synchronization.

Requirements:
- Async tasks should request CPU work
- CPU work must run inside a thread
- Thread modifies a shared variable protected by Lock
- Async orchestration with thread safety
- Parallel execution without data corruption
"""
def cpu_worker():

    global shared_counter
    for i in range(10**6):
        with lock:
            shared_counter += 1
    return shared_counter

async def async_worker(i):

    print(f"Task {i}: Start")
    await asyncio.to_thread(cpu_worker)
    print(f"Task {i}: Finish")

async def main_hybrid():
    global shared_counter
    shared_counter = 0
    tasks = [async_worker(i) for i in range(8)]
    await asyncio.gather(*tasks)

    print("Final counter:", shared_counter)


if __name__ == "__main__":
    print("\n--- Task 1 ---");  run_sync_tasks()
    print("\n--- Task 2 ---");  asyncio.run(run_async_sequential())
    print("\n--- Task 3 ---");  asyncio.run(run_async_concurrent())
    print("\n--- Task 4 ---");  asyncio.run(blocking())
    print("\n--- Task 5 ---");  asyncio.run(yielding_tasks())
    print("\n--- Task 6 ---");  asyncio.run(run_to_thread())
    print("\n--- Task 7 ---")
    print("Expected:", N_THREADS * N_INCREMENTS)
    print("Without lock:", run_race_condition_simulation(increment_without_lock))
    print("With lock:   ", run_race_condition_simulation(increment_with_lock))
    print("\n--- Task 8 ---");  asyncio.run(main_hybrid())