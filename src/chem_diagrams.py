"""Phase 4. Purpose-built, chemically-accurate visuals — deliberately NOT routed
through generic AI video generation, since those models aren't reliable for real
molecular structures or balanced equations.

render_molecule / render_reaction use RDKit (static images, no external binary
needed). render_equation_animation uses Manim, which shells out to ffmpeg to
encode the final video — that has to be installed and on PATH separately.
"""

from pathlib import Path


def render_molecule(smiles: str, out_path: str) -> str:
    from rdkit import Chem
    from rdkit.Chem import Draw

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES, RDKit couldn't parse it: {smiles!r}")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Draw.MolToFile(mol, str(out_path), size=(600, 600))
    return str(out_path)


def render_reaction(reactants: list[str], products: list[str], out_path: str) -> str:
    from rdkit.Chem import AllChem, Draw

    if not reactants or not products:
        raise ValueError("render_reaction needs at least one reactant and one product SMILES")

    rxn_smarts = f"{'.'.join(reactants)}>>{'.'.join(products)}"
    rxn = AllChem.ReactionFromSmarts(rxn_smarts, useSmiles=True)
    if rxn is None:
        raise ValueError(f"RDKit couldn't parse reaction: {rxn_smarts!r}")

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = Draw.ReactionToImage(rxn)
    img.save(str(out_path))
    return str(out_path)


def render_equation_animation(equation: str, out_path: str) -> str:
    """Renders `equation` being written on screen as a short Manim clip.

    Uses plain Text (Pango), not MathTex/Tex, so this doesn't also require a
    LaTeX install — but Manim still shells out to ffmpeg to encode the final
    video, so this will raise if ffmpeg isn't on PATH.
    """
    import shutil

    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "ffmpeg is not on PATH — required by Manim to encode video. Install "
            "ffmpeg and retry."
        )

    from manim import Scene, Text, Write, config

    class _EquationScene(Scene):
        def construct(self):
            self.play(Write(Text(equation)))
            self.wait()

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    config.media_dir = str(out_path.parent)
    config.output_file = out_path.stem
    config.pixel_width = 1920
    config.pixel_height = 1080

    scene = _EquationScene()
    scene.render()

    rendered = Path(scene.renderer.file_writer.movie_file_path)
    if rendered != out_path:
        rendered.replace(out_path)
    return str(out_path)
