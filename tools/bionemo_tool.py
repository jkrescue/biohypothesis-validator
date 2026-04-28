"""BioNeMo NIM wrappers — ESMFold (protein structure) + DiffDock (docking) + MolMIM (molecule)."""

import os
import httpx
from langchain_core.tools import tool

_API_KEY = os.getenv("NVIDIA_API_KEY", "")
_BASE = os.getenv("BIONEMO_NIM_BASE_URL", "https://health.api.nvidia.com/v1")
_HEADERS = {"Authorization": f"Bearer {_API_KEY}", "Content-Type": "application/json"}


def _post(path: str, payload: dict, timeout: int = 60) -> dict:
    url = f"{_BASE}{path}"
    with httpx.Client(timeout=timeout) as client:
        r = client.post(url, json=payload, headers=_HEADERS)
        r.raise_for_status()
        return r.json()


# ── ESMFold ───────────────────────────────────────────────────────────────────

@tool
def predict_protein_structure(sequence: str) -> str:
    """Predict 3D structure of a protein from its amino acid sequence using ESMFold.
    Returns a brief summary of predicted structural properties.

    Args:
        sequence: Amino acid sequence (single-letter code, e.g. MKTIIALSYIFCLVFA...)
    """
    try:
        data = _post("/biology/nvidia/esmfold", {"sequence": sequence})
        # ESMFold returns pLDDT (per-residue confidence) and PDB structure
        mean_plddt = data.get("mean_plddt", data.get("plddt", "N/A"))
        ptm = data.get("ptm", "N/A")
        return (
            f"ESMFold prediction complete.\n"
            f"- Mean pLDDT (confidence): {mean_plddt}\n"
            f"- pTM score (global fold quality): {ptm}\n"
            f"- pLDDT > 70 = reliable structure; > 90 = high confidence\n"
            f"- PDB structure available (truncated for display)"
        )
    except httpx.HTTPStatusError as e:
        return f"ESMFold API error: {e.response.status_code} — {e.response.text[:200]}"
    except Exception as e:
        return f"ESMFold error: {e}"


# ── DiffDock ──────────────────────────────────────────────────────────────────

@tool
def dock_ligand_to_protein(protein_pdb: str, ligand_smiles: str) -> str:
    """Predict binding pose and confidence score of a small molecule docking to a protein using DiffDock.

    Args:
        protein_pdb: Protein structure in PDB format (string)
        ligand_smiles: Ligand SMILES string (e.g. CC(=O)Oc1ccccc1C(=O)O for aspirin)
    """
    try:
        payload = {
            "protein": protein_pdb,
            "ligand": ligand_smiles,
            "ligand_file_type": "smiles",
            "num_poses": 5,
            "time_divisions": 20,
            "steps": 18,
        }
        data = _post("/biology/nvidia/diffdock", payload, timeout=120)
        poses = data.get("ligand_positions", [])
        scores = data.get("position_confidence", [])
        if poses and scores:
            best_score = max(scores)
            return (
                f"DiffDock docking complete. {len(poses)} poses generated.\n"
                f"- Best confidence score: {best_score:.3f} (higher = better predicted binding)\n"
                f"- Score > 0 suggests plausible binding; > 0.5 suggests strong binding"
            )
        return f"DiffDock returned no poses. Raw response: {str(data)[:300]}"
    except httpx.HTTPStatusError as e:
        return f"DiffDock API error: {e.response.status_code} — {e.response.text[:200]}"
    except Exception as e:
        return f"DiffDock error: {e}"


# ── MolMIM ────────────────────────────────────────────────────────────────────

@tool
def get_molecule_properties(smiles: str) -> str:
    """Get molecular embedding and generate similar molecules using MolMIM.
    Useful for understanding molecular similarity and generating drug-like variants.

    Args:
        smiles: Molecule SMILES string (e.g. CCO for ethanol)
    """
    try:
        data = _post(
            "/biology/nvidia/molmim/v1/generate",
            {"smi": smiles, "num_molecules": 3, "iterations": 10},
            timeout=60,
        )
        generated = data.get("molecules", [])
        if generated:
            mol_list = "\n".join(f"  - {m.get('sample', m)}" for m in generated[:3])
            return (
                f"MolMIM analysis of {smiles}:\n"
                f"- Input molecule processed successfully\n"
                f"- Generated {len(generated)} similar molecules:\n{mol_list}"
            )
        return f"MolMIM returned: {str(data)[:300]}"
    except httpx.HTTPStatusError as e:
        return f"MolMIM API error: {e.response.status_code} — {e.response.text[:200]}"
    except Exception as e:
        return f"MolMIM error: {e}"
