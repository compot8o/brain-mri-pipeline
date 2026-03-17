import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy.stats import f_oneway, ttest_ind

# Load atlas-based results
df = pd.read_csv(r"C:\Users\jelly\hippocampus_project\results\hippocampal_volumes_atlas.csv")

print(f"Loaded data for {len(df)} subjects")
print(f"Groups: {df['group'].value_counts().to_dict()}")

# Group volumes for statistical analysis
ad_vol = df[df['group'] == 'ad']['total_vol_mm3']
mci_vol = df[df['group'] == 'mci']['total_vol_mm3'] 
nc_vol = df[df['group'] == 'nc']['total_vol_mm3']

# ANOVA
f_stat, p_val = f_oneway(ad_vol, mci_vol, nc_vol)
print(f"\nANOVA Results:")
print(f"F-statistic = {f_stat:.2f}, p-value = {p_val:.6f}")

# Post-hoc t-tests
print("\nPairwise Comparisons:")
t_ad_mci, p_ad_mci = ttest_ind(ad_vol, mci_vol)
t_ad_nc, p_ad_nc = ttest_ind(ad_vol, nc_vol)
t_mci_nc, p_mci_nc = ttest_ind(mci_vol, nc_vol)

print(f"AD vs MCI: t = {t_ad_mci:.2f}, p = {p_ad_mci:.6f}")
print(f"AD vs NC: t = {t_ad_nc:.2f}, p = {p_ad_nc:.6f}")
print(f"MCI vs NC: t = {t_mci_nc:.2f}, p = {p_mci_nc:.6f}")

# Visualization
plt.figure(figsize=(10, 6))
sns.boxplot(x='group', y='total_vol_mm3', data=df, order=['nc', 'mci', 'ad'])
plt.title("Hippocampal Volume by Diagnostic Group (Atlas-Based)", fontsize=14)
plt.ylabel("Volume (mm³)", fontsize=12)
plt.xlabel("Diagnostic Group", fontsize=12)
plt.xticks([0, 1, 2], ['Normal Control', 'Mild Cognitive Impairment', "Alzheimer's Disease"])
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Save plot
plot_path = r"C:\Users\jelly\hippocampus_project\results\atlas_hippocampal_volumes.png"
plt.savefig(plot_path, dpi=300, bbox_inches='tight')
plt.show()

print(f"\nVisualization saved to: {plot_path}")
