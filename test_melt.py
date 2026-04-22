import pandas as pd
from simulator import generate_traffic
from detector import analyze_batch
history = pd.DataFrame(columns=['Iteration', 'Scenario', 'Entropie_Src_IP', 'Entropie_Dst_IP', 'Entropie_Dst_Port'])
for i in range(1, 4):
    df_packets = generate_traffic('Normal', 1000)
    entropies = analyze_batch(df_packets)
    new_row = {'Iteration': i, 'Scenario': 'Normal', **entropies}
    history = pd.concat([history, pd.DataFrame([new_row])], ignore_index=True)
melted_df = history.melt(id_vars=['Iteration', 'Scenario'], value_vars=['Entropie_Src_IP', 'Entropie_Dst_IP', 'Entropie_Dst_Port'], var_name='Caractéristique', value_name='Entropie (bits)')
print(melted_df)
