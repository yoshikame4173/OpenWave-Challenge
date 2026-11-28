# OpenWave-Challenge

**How can we maximize wave height by optimizing the motion of an oscillating sphere?**

球体をどのように運動させれば、最も大きな波を生成できるのか？

An open CFD research challenge for wave generation and motion optimization using OpenFOAM.

OpenFOAMを用いた造波および運動条件の最適化に関するオープン研究プロジェクトです。

## 1. Objective / 研究目的

The objective is to maximize generated wave height by optimizing the vertical motion of a spherical wave generator.

球体の上下運動を最適化することで、生成される波の波高を最大化することを目的とします。

Participants are encouraged to explore different motion parameters, propose new approaches, and share their simulation results.

## 2. Simulation Specifications / 計算仕様

| Parameter | Specification |
|---|---|
| CFD software | OpenFOAM v2406 |
| Solver | overInterDyMFoam |
| Free-surface method | VOF |
| Moving mesh | Overset Mesh |
| Computational domain | 3D half-domain with symmetry |
| Tank dimensions | 125 × 50 × 62.5 m |
| Sphere diameter | 20 m |
| Vertical stroke | 4 m |
| Initial water level | 9.375 m |
| Number of cells | 174,214 |
| Motion cycles | 5 |
| Simulation duration | 24 s |
| Output interval | 0.075 s |
| Surface tension | 0.072 N/m |

## 3. Optimization Parameters / 最適化対象

- Downward velocity / 下降速度
- Upward velocity / 上昇速度
- Acceleration and deceleration duration / 加減速時間
- Motion period / 運動周期
- Motion profile / 運動波形

The initial challenge focuses on motion optimization while maintaining the baseline geometry and computational conditions.

初期段階では、基準モデルの形状および計算条件を維持した状態で、運動条件の最適化を行います。

## 4. Evaluation / 評価方法

Wave height is evaluated using the difference in elevation between adjacent wave crests and troughs.

波高は、隣接する波峰と波谷の水位差によって評価します。

The free surface is identified using alpha.water = 0.5.

### Wave gauges / 波高観測位置

- X = 60.000 m
- X = 73.333 m
- X = 86.667 m
- X = 100.000 m
- X = 113.333 m

All gauges are located at Z = 7.5 m.

The primary evaluation position is provisionally set to X = 60 m.

## 5. Current Reference Result / 現在の参考記録

| Parameter | Value |
|---|---:|
| Downward velocity | 3.0 m/s |
| Upward velocity | 2.5 m/s |
| Acceleration/deceleration duration | 0.5 s |
| Motion period | 3.9333 s |
| Maximum wave height at X = 60 m | 1.863 m |
| Maximum wave height at X = 73.333 m | 1.241 m |
| Maximum wave height at X = 86.667 m | 0.816 m |

These results were obtained using the original baseline simulation.

この記録は既存の基準モデルによる計算結果です。

## 6. Repository Structure / ファイル構成

- baseline/ — Baseline OpenFOAM case
- scripts/ — Motion configuration and case generation scripts
- settings.json — Simulation and motion parameters
- runs/ — Locally generated simulation cases (not tracked)

## 7. Development Status / 開発状況

**Alpha — Research in progress**

- Baseline CFD simulation: Completed
- Parameterized motion model: Implemented
- Automated case generation: Implemented
- Mesh consistency check: Completed
- Parallel decomposition: Completed
- CFD verification of the automated workflow: Pending
- Generalized wave-height analysis: In development

### Known Mesh Quality Issues

The baseline mesh contains the following known issues:

- 39 underdetermined cells
- 1,231 concave cells
- 640 faces with low interpolation weights

These cell and face sets have been verified to match the original baseline mesh.

Successful simulation does not guarantee numerical accuracy or physical validity.

## 8. Participation / 参加方法

Researchers, CFD engineers, students, developers, and anyone interested in fluid dynamics are welcome.

研究者、CFD技術者、学生、開発者、流体力学に関心のある方の参加を歓迎します。

- Explore new motion conditions.
- Share simulation results.
- Propose improvements.
- Report numerical or technical issues.

Detailed participation rules and technical documentation will be published on Zenn.

## 9. Documentation and Updates

- GitHub: Simulation models and collaborative development
- Zenn: Technical documentation and participation rules
- X: Research updates and announcements

## 10. License

Original project files are licensed under the MIT License.

Third-party components remain subject to their respective licenses.

OpenFOAM is distributed under the GNU General Public License (GPL).

本プロジェクトの独自著作物はMITライセンスで公開します。第三者の著作物には、それぞれの既存ライセンスが適用されます。

---

**OpenWave-Challenge**

An open exploration of wave generation through computational fluid dynamics.
