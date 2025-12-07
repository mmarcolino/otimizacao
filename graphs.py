import pandas as pd
import matplotlib.pyplot as plt

# Carregar o CSV
df = pd.read_csv("resultados.csv")

# Estatísticas agregadas
grouped = df.groupby(['num_machines', 'num_tasks', 'algorithm']).agg(
    makespan_mean=('makespan', 'mean'),
    makespan_std=('makespan', 'std'),
    runtime_mean=('runtime_seconds', 'mean'),
    runtime_std=('runtime_seconds', 'std')
).reset_index()

grouped = grouped.sort_values(['num_machines', 'num_tasks', 'algorithm'])

num_machines_list = sorted(grouped['num_machines'].unique())
algorithms = sorted(grouped['algorithm'].unique())

# 1) Gráficos de makespan médio por número de máquinas
for m in num_machines_list:
    subset = grouped[grouped['num_machines'] == m]
    plt.figure()
    for alg in algorithms:
        sub_alg = subset[subset['algorithm'] == alg]
        if not sub_alg.empty:
            plt.plot(
                sub_alg['num_tasks'],
                sub_alg['makespan_mean'],
                marker='o',
                label=alg,
            )
    plt.xlabel('Número de tarefas')
    plt.ylabel('Makespan médio')
    plt.title(f'Makespan médio por algoritmo - {m} máquinas')
    plt.legend()
    plt.grid(True, linestyle='--', linewidth=0.5)
    plt.savefig(f"makespan_{m}_maquinas.png", bbox_inches='tight')
    plt.close()

# 2) Gráficos de tempo médio por número de máquinas
for m in num_machines_list:
    subset = grouped[grouped['num_machines'] == m]
    plt.figure()
    for alg in algorithms:
        sub_alg = subset[subset['algorithm'] == alg]
        if not sub_alg.empty:
            plt.plot(
                sub_alg['num_tasks'],
                sub_alg['runtime_mean'],
                marker='o',
                label=alg,
            )
    plt.xlabel('Número de tarefas')
    plt.ylabel('Tempo médio de execução (s)')
    plt.title(f'Tempo médio por algoritmo - {m} máquinas')
    plt.legend()
    plt.grid(True, linestyle='--', linewidth=0.5)
    plt.savefig(f"runtime_{m}_maquinas.png", bbox_inches='tight')
    plt.close()

# 3) Gráfico global de makespan médio por algoritmo
overall = df.groupby('algorithm').agg(
    makespan_mean=('makespan', 'mean'),
    runtime_mean=('runtime_seconds', 'mean')
).reset_index()

plt.figure()
plt.bar(overall['algorithm'], overall['makespan_mean'])
plt.xlabel('Algoritmo')
plt.ylabel('Makespan médio (todas as instâncias)')
plt.title('Comparação global de makespan médio por algoritmo')
plt.savefig("makespan_global_algoritmos.png", bbox_inches='tight')
plt.close()

# 4) Gráfico global de tempo médio por algoritmo
plt.figure()
plt.bar(overall['algorithm'], overall['runtime_mean'])
plt.xlabel('Algoritmo')
plt.ylabel('Tempo médio de execução (s)')
plt.title('Comparação global de tempo médio por algoritmo')
plt.savefig("runtime_global_algoritmos.png", bbox_inches='tight')
plt.close()

