# 하네스 공통 입력 자료

## 목표

라세미체 플루옥세틴 free base; canonical isomeric SMILES `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`. 동일한 `skill/SKILL.md`와 이 입력을 사용해 Solar Mini 4.5로 한국어 결과 통합 초안을 작성한다. 입력 사실을 보존하고 미실행 항목을 만들어내지 않는다.

## 검증 경로

AiZynthFinder solved route 0, 2 steps, 2/2 leaf starting materials in configured ZINC stock. Both reaction template classification labels are `Unrecognized`; this is not search failure.

1. `CNCCC(=O)c1ccccc1 >> CNCCC(O)c1ccccc1` (amino-ketone reduction)
2. `CNCCC(O)c1ccccc1 . Fc1ccc(C(F)(F)F)cc1 >> CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1` (aryl ether formation)

## Conditions and yields

- ASKCOS: 5 ranked candidates per step. Step 1 top candidate is incomplete because it omits a reductant. Step 2 top candidate uses DMSO, NaH, 337.98 K. Scores are rankings, not probabilities.
- Parrot: 15 ranked candidates per step. Step 1 top candidate is MeOH + NaBH4. Step 2 top candidate is DMSO + NaH. USPTO checkpoint was run with temperature prediction disabled; ranking scores are not probabilities.
- RXN Yields standardized outputs: step 1 `0.4874815643`; step 2 `-0.7263706326`. Neither is a percentage. The exact checkpoint training-split scaler is unavailable and domain applicability is not established, so do not convert these to reported yields.
- DRFP: no applicable fluoxetine yield output. The installed saved regressor is Buchwald–Hartwig-domain and incompatible; it should not be forced onto these reactions.
- SynthEx: prior three runs did not produce a valid route; graph/attachment errors were recorded. Do not present it as a valid route prediction.

## EPI Suite web beta

Input is neutral free-base SMILES. Screening estimates: MP 105.27 °C; BP 347.23 °C; vapor pressure at 25 °C 0.00336 Pa; logKow 4.648; water solubility WSKOWWIN 11.83 mg/L and WATERNT 0.958 mg/L; Henry constant 8.90e-8 atm·m3/mol; logKoc 4.971. Values are estimates, not experimental data; salt form can change them. Eight surfactant/polymer ECOSAR modules failed their input requirements; main listed property modules returned estimates.

## 3D proxy

For each molecule, RDKit ETKDGv3 generated 30 conformers (seed 20261220), followed by MMFF94s minimization. Mean reactive-atom SASA: amino-ketone carbonyl C 4.43 Å²; amino-alcohol O 23.67 Å²; aryl-fluoride ipso C 3.08 Å²; aryl F 64.94 Å². A multi-molecule SDF is supplied for Discovery Studio Visualizer. SASA is a conformer-based local exposure proxy; no solvent, reaction pair, transition state, or kinetic simulation was done, and the numerical result is RDKit, not a Discovery Studio calculation.

## Output request

Return a concise Korean synthesis-results interpretation with sections: (1) selected route and conditions, (2) yield interpretation, (3) why some outputs appear failed and how the workflow handles them, (4) EPI/3D additional analysis and limitations, (5) integrated conclusion. Distinguish successful inference, inapplicable output, and model execution failure. Do not invent literature/experimental values, percentages, reaction validation, or Discovery Studio calculations. Do not edit files.
