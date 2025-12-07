import random
import time
from dataclasses import dataclass
from typing import List, Tuple, Dict


@dataclass
class ScheduleResult:
    machine_loads: List[int]
    machine_tasks: List[List[int]]
    makespan: int
    runtime_seconds: float


def compute_makespan(machine_loads: List[int]) -> int:
    return max(machine_loads) if machine_loads else 0


def initialize_empty_schedule(num_machines: int) -> Tuple[List[int], List[List[int]]]:
    machine_loads = [0 for _ in range(num_machines)]
    machine_tasks = [[] for _ in range(num_machines)]
    return machine_loads, machine_tasks


def list_scheduling(processing_times: List[int], num_machines: int) -> ScheduleResult:
    start_time = time.perf_counter()

    machine_loads, machine_tasks = initialize_empty_schedule(num_machines)

    for task_index, processing_time in enumerate(processing_times):
        best_machine = min(range(num_machines), key=lambda i: machine_loads[i])
        machine_loads[best_machine] += processing_time
        machine_tasks[best_machine].append(task_index)

    makespan = compute_makespan(machine_loads)
    runtime_seconds = time.perf_counter() - start_time

    return ScheduleResult(machine_loads, machine_tasks, makespan, runtime_seconds)


def lpt(processing_times: List[int], num_machines: int) -> ScheduleResult:
    start_time = time.perf_counter()

    machine_loads, machine_tasks = initialize_empty_schedule(num_machines)

    indexed_tasks = list(enumerate(processing_times))
    indexed_tasks.sort(key=lambda x: x[1], reverse=True)

    for task_index, processing_time in indexed_tasks:
        best_machine = min(range(num_machines), key=lambda i: machine_loads[i])
        machine_loads[best_machine] += processing_time
        machine_tasks[best_machine].append(task_index)

    makespan = compute_makespan(machine_loads)
    runtime_seconds = time.perf_counter() - start_time

    return ScheduleResult(machine_loads, machine_tasks, makespan, runtime_seconds)


def build_schedule_from_assignment(
    processing_times: List[int],
    machine_tasks: List[List[int]],
) -> Tuple[List[int], List[List[int]]]:
    num_machines = len(machine_tasks)
    machine_loads, new_machine_tasks = initialize_empty_schedule(num_machines)

    for machine_index in range(num_machines):
        for task_index in machine_tasks[machine_index]:
            processing_time = processing_times[task_index]
            machine_loads[machine_index] += processing_time
            new_machine_tasks[machine_index].append(task_index)

    return machine_loads, new_machine_tasks


def lpt_with_local_search(
    processing_times: List[int],
    num_machines: int,
    max_iterations: int = 1000,
) -> ScheduleResult:
    start_time = time.perf_counter()

    base_result = lpt(processing_times, num_machines)
    machine_loads = base_result.machine_loads[:]
    machine_tasks = [tasks[:] for tasks in base_result.machine_tasks]
    best_makespan = base_result.makespan

    num_machines = len(machine_tasks)

    iteration = 0
    improved = True

    while improved and iteration < max_iterations:
        improved = False
        iteration += 1

        machine_with_max_load = max(range(num_machines), key=lambda i: machine_loads[i])
        current_max_load = machine_loads[machine_with_max_load]

        tasks_on_max_machine = machine_tasks[machine_with_max_load][:]

        for task_index in tasks_on_max_machine:
            for other_machine in range(num_machines):
                if other_machine == machine_with_max_load:
                    continue

                processing_time = processing_times[task_index]

                new_loads = machine_loads[:]
                new_loads[machine_with_max_load] -= processing_time
                new_loads[other_machine] += processing_time

                new_makespan = compute_makespan(new_loads)

                if new_makespan < best_makespan:
                    machine_tasks[machine_with_max_load].remove(task_index)
                    machine_tasks[other_machine].append(task_index)
                    machine_loads = new_loads
                    best_makespan = new_makespan
                    improved = True
                    break

            if improved:
                break

    final_machine_loads, final_machine_tasks = build_schedule_from_assignment(
        processing_times, machine_tasks
    )
    final_makespan = compute_makespan(final_machine_loads)
    runtime_seconds = time.perf_counter() - start_time

    return ScheduleResult(final_machine_loads, final_machine_tasks, final_makespan, runtime_seconds)


def generate_random_instance(
    num_tasks: int,
    num_machines: int,
    min_processing_time: int = 1,
    max_processing_time: int = 100,
    seed: int | None = None,
) -> Dict:
    if seed is not None:
        random.seed(seed)

    processing_times = [
        random.randint(min_processing_time, max_processing_time)
        for _ in range(num_tasks)
    ]

    return {
        "num_tasks": num_tasks,
        "num_machines": num_machines,
        "processing_times": processing_times,
    }


def run_experiment_suite() -> None:
    num_machines_list = [2, 4, 8]
    num_tasks_list = [20, 50, 100, 200]
    num_instances_per_setting = 10

    print("num_tasks,num_machines,algorithm,instance_index,makespan,runtime_seconds")

    global_seed = 42

    for num_machines in num_machines_list:
        for num_tasks in num_tasks_list:
            for instance_index in range(num_instances_per_setting):
                instance_seed = global_seed + hash((num_tasks, num_machines, instance_index))
                instance = generate_random_instance(
                    num_tasks=num_tasks,
                    num_machines=num_machines,
                    seed=instance_seed,
                )
                processing_times = instance["processing_times"]

                ls_result = list_scheduling(processing_times, num_machines)
                print(
                    f"{num_tasks},{num_machines},LS,{instance_index},"
                    f"{ls_result.makespan},{ls_result.runtime_seconds:.6f}"
                )

                lpt_result = lpt(processing_times, num_machines)
                print(
                    f"{num_tasks},{num_machines},LPT,{instance_index},"
                    f"{lpt_result.makespan},{lpt_result.runtime_seconds:.6f}"
                )

                lpt_ls_result = lpt_with_local_search(processing_times, num_machines)
                print(
                    f"{num_tasks},{num_machines},LPT_LS,{instance_index},"
                    f"{lpt_ls_result.makespan},{lpt_ls_result.runtime_seconds:.6f}"
                )


def example_single_instance() -> None:
    num_tasks = 10
    num_machines = 3
    instance = generate_random_instance(num_tasks, num_machines, seed=123)
    processing_times = instance["processing_times"]

    print("Processing times:", processing_times)
    print("Machines:", num_machines)

    ls_result = list_scheduling(processing_times, num_machines)
    lpt_result = lpt(processing_times, num_machines)
    lpt_ls_result = lpt_with_local_search(processing_times, num_machines)

    print("\nList Scheduling (LS)")
    print("Machine loads:", ls_result.machine_loads)
    print("Machine tasks:", ls_result.machine_tasks)
    print("Makespan:", ls_result.makespan)
    print("Runtime (s):", ls_result.runtime_seconds)

    print("\nLongest Processing Time (LPT)")
    print("Machine loads:", lpt_result.machine_loads)
    print("Machine tasks:", lpt_result.machine_tasks)
    print("Makespan:", lpt_result.makespan)
    print("Runtime (s):", lpt_result.runtime_seconds)

    print("\nLPT + Local Search")
    print("Machine loads:", lpt_ls_result.machine_loads)
    print("Machine tasks:", lpt_ls_result.machine_tasks)
    print("Makespan:", lpt_ls_result.makespan)
    print("Runtime (s):", lpt_ls_result.runtime_seconds)


if __name__ == "__main__":
    # example_single_instance()
    # Para rodar a bateria de experimentos e jogar em CSV, descomente:
    run_experiment_suite()

