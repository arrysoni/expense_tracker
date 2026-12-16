"""
Lesson 08: Singleton

Run from the project root:
    python3 -m practice.lesson08_singleton

What a Singleton is:
    A class that only ever creates ONE object. Every "new" call returns
    that same object.

When it's OK:
    Read-only config, a logger, a database connection pool.

Why it's often avoided:
    It's global state. Anyone can change it and everyone sees the change.
    Tests share it, so they stop being isolated and become flaky
    (pass alone, fail in the full suite).
    Dependency injection gives "one shared object" without that problem:
    create one instance at startup and pass it in.
"""

import threading
import time


# ---------------------------------------------------------------------------
# 1. Where data lives: on the CLASS vs on each OBJECT
# ---------------------------------------------------------------------------
# Class = cookie cutter. Object = one cookie.
# Class attribute = a note taped to the cutter: ONE copy, shared by all.
# Instance attribute (self.x) = frosting on each cookie: each object has its own.

class Counter:
    shared_total = 0              # on the CLASS: one shared copy

    def __init__(self):
        self.my_count = 0         # on each OBJECT: its own copy


first_counter = Counter()
second_counter = Counter()

first_counter.my_count = 5
print("1a:", second_counter.my_count)       # 0  -> each object has its own my_count

Counter.shared_total = 10
print("1b:", first_counter.shared_total,
      second_counter.shared_total)          # 10 10 -> both read the one shared copy


# ---------------------------------------------------------------------------
# 2. A normal class: every call makes a NEW object
# ---------------------------------------------------------------------------

class NormalConfig:
    def __init__(self):
        self.db_path = "expenses.db"


first_normal = NormalConfig()
second_normal = NormalConfig()
print("2:", first_normal is second_normal)  # False -> two separate objects


# ---------------------------------------------------------------------------
# 3. Basic Singleton
# ---------------------------------------------------------------------------
# __new__ CREATES the object (runs before __init__).
# Overriding it lets the class say "don't make a new one, return the stored one."
# _instance lives on the class, so every call sees the same stored value.

class AppConfig:
    _instance = None                         # the note on the cookie cutter

    def __new__(cls):
        if cls._instance is None:            # first call only: really create it
            cls._instance = super().__new__(cls)
            cls._instance.db_path = "expenses.db"
        return cls._instance                 # every call: the same object


first_config = AppConfig()
second_config = AppConfig()
print("3a:", first_config is second_config)  # True -> __new__ returned the stored object

first_config.db_path = "test.db"
print("3b:", second_config.db_path)          # test.db -> two NAMES for ONE object

# Gotcha: don't set values in __init__ on a Singleton.
# __init__ runs on EVERY AppConfig() call, so it would reset db_path each time.


# ---------------------------------------------------------------------------
# 4. Why Singletons hurt tests
# ---------------------------------------------------------------------------
# If ExpenseRepository were a Singleton:
#   Test 1: ExpenseRepository(":memory:") -> adds an expense (id 1)
#   Test 2: ExpenseRepository(":memory:") -> gets the SAME repository back,
#           with test 1's expense still inside. The ":memory:" argument is ignored.
#   test_add_expense_saves_and_assigns_id expects id == 1 but gets 2 -> fails,
#   but only when other tests ran first. That's a flaky test.
#
# Tech-screen line:
#   "A Singleton is global state, so tests share it and stop being isolated.
#    I prefer creating one instance at startup and passing it in, which gives
#    the same effect but lets each test pass its own fresh one."


# ---------------------------------------------------------------------------
# 5. Thread safety: the race condition
# ---------------------------------------------------------------------------
# Two threads call at almost the same time:
#   A: _instance is None? yes
#   B: _instance is None? yes   (A hasn't stored its object yet)
#   A: creates object #1
#   B: creates object #2        -> two objects; the Singleton is broken
#
# time.sleep below widens the gap between "check" and "create" so the race
# happens every time in this demo. In real code the gap is tiny, which is why
# this bug is rare and hard to reproduce.

def count_objects_created(config_class, number_of_threads=10):
    """Start several threads that each call config_class() at once.
    Return how many DIFFERENT objects were created."""
    created_objects = []

    def create_config():
        created_objects.append(config_class())

    threads = [threading.Thread(target=create_config) for _ in range(number_of_threads)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()                          # wait for every thread to finish

    return len({id(created) for created in created_objects})   # unique objects


class UnsafeConfig:
    """No lock at all."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            time.sleep(0.01)                   # every thread passes the check during this gap
            cls._instance = super().__new__(cls)
        return cls._instance


class LockWithoutRecheckConfig:
    """Has a lock, but no check 2 inside it."""
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:              # check 1
            time.sleep(0.01)
            with cls._lock:                    # threads take turns here...
                cls._instance = super().__new__(cls)   # ...but each one still creates
        return cls._instance


class SafeConfig:
    """Double-checked locking."""
    _instance = None
    _lock = threading.Lock()                   # on the class, shared like _instance

    def __new__(cls):
        if cls._instance is None:              # check 1: speed, no lock once it exists
            time.sleep(0.01)
            with cls._lock:                    # only one thread at a time past here
                if cls._instance is None:      # check 2: correctness, look AGAIN
                    cls._instance = super().__new__(cls)
        return cls._instance


print("5a unsafe:      ", count_objects_created(UnsafeConfig))             # more than 1 (usually 10)
print("5b lock, no re-check:", count_objects_created(LockWithoutRecheckConfig))  # more than 1 (usually 10)
print("5c double-checked:  ", count_objects_created(SafeConfig))           # 1

# Why check 2 is needed:
#   B passes check 1, then WAITS at the lock while A creates the object.
#   B's decision ("I need to create it") is now stale.
#   Without check 2, B creates a second object and overwrites _instance.
#   Check 2 makes B look again after getting the lock: "A already made it."
#
# Tech-screen line:
#   "Check 1 avoids taking the lock on every call once the object exists.
#    Check 2 is needed because a thread can pass check 1, wait at the lock
#    while another thread creates the object, and would otherwise create a
#    second instance."


# ---------------------------------------------------------------------------
# 6. The Python way most people actually use
# ---------------------------------------------------------------------------
# Python imports each module only once, so a module-level object is already
# shared everywhere. No __new__ tricks needed:
#
#   # app/config.py
#   class AppConfig:
#       db_path = "expenses.db"
#
#   settings = AppConfig()
#
#   # anywhere else
#   from app.config import settings
#
# My expense tracker gets "one shared repository" without a Singleton:
# main.py creates one ExpenseRepository and passes it into ExpenseService.
# That's dependency injection.