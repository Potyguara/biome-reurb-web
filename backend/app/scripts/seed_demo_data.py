"""
Dados FICTÍCIOS para o ambiente de demonstração do Amazonika REURB.

Cria um projeto de exemplo com quadras, lotes vetorizados, selagens,
cadastros sociais e físicos e documentos de exemplo. Nenhum nome, CPF ou
endereço corresponde a pessoas reais. Não rodar em produção.

Uso (dentro do container do backend da demo):
    python -m app.scripts.seed_demo_data
"""

from __future__ import annotations

import math
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.project import Project
from app.models.reurb import (
    Document,
    Lot,
    PhysicalRegistration,
    Seal,
    SocialRegistration,
)

PROJECT_NAME = "REURB-S Jardim das Palmeiras (demonstração)"

# Origem da malha fictícia (área urbana genérica em Macapá-AP).
ORIGIN_LAT = -0.0012
ORIGIN_LON = -51.0985
M_LAT = 1 / 110_574
M_LON = 1 / (111_320 * math.cos(math.radians(ORIGIN_LAT)))

BLOCKS = ["A", "B", "C", "D"]
LOTS_PER_SIDE = 6  # 2 fileiras de 6 lotes por quadra = 12 lotes
LOT_W, LOT_D, STREET = 15.0, 28.0, 14.0

FIRST = [
    "Maria", "José", "Ana", "Francisco", "Antônia", "João", "Raimunda",
    "Antônio", "Francisca", "Carlos", "Luzia", "Paulo", "Rosilene", "Manoel",
    "Edinalva", "Sebastião", "Joelma", "Raimundo", "Cleide", "Benedito",
    "Marlene", "Pedro", "Socorro", "Lucas", "Patrícia", "Márcio", "Elane",
]
LAST = [
    "da Silva", "dos Santos", "Pereira", "Ferreira", "Costa", "Rodrigues",
    "Almeida", "Nascimento", "Lima", "Araújo", "Sousa", "Barbosa", "Cardoso",
    "Ramos", "Pinheiro", "Monteiro", "Brito", "Tavares", "Moraes",
]
PROFESSIONS = [
    "Autônomo(a)", "Pescador(a)", "Diarista", "Comerciante", "Professor(a)",
    "Pedreiro", "Aposentado(a)", "Agricultor(a)", "Vendedor(a)", "Motorista",
]


def fake_cpf(rng: random.Random) -> str:
    n = [rng.randint(0, 9) for _ in range(9)]
    for _ in range(2):
        s = sum(v * w for v, w in zip(n, range(len(n) + 1, 1, -1)))
        d = 11 - s % 11
        n.append(0 if d >= 10 else d)
    return "".join(map(str, n))


def to_lonlat(x: float, y: float) -> list[float]:
    return [round(ORIGIN_LON + x * M_LON, 8), round(ORIGIN_LAT + y * M_LAT, 8)]


def lot_polygon(x0: float, y0: float, w: float, d: float, jitter: float, rng) -> list:
    pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + d), (x0, y0 + d)]
    pts = [(x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)) for x, y in pts]
    ring = [to_lonlat(x, y) for x, y in pts]
    ring.append(ring[0])
    return ring, pts


def shoelace(pts) -> tuple[float, float]:
    area = 0.0
    per = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        area += x1 * y2 - x2 * y1
        per += math.hypot(x2 - x1, y2 - y1)
    return abs(area) / 2, per


def sample_document(path: Path, title: str, subtitle: str) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1240, 1754), "#f7f8f7")
    draw = ImageDraw.Draw(img)
    try:
        font_big = ImageFont.truetype("DejaVuSans-Bold.ttf", 64)
        font = ImageFont.truetype("DejaVuSans.ttf", 36)
    except OSError:
        font_big = ImageFont.load_default(size=64)
        font = ImageFont.load_default(size=36)
    draw.rectangle([0, 0, 1240, 180], fill="#1d1f1f")
    draw.rectangle([0, 180, 1240, 196], fill="#208c01")
    draw.text((70, 60), "AMAZONIKA REURB", fill="white", font=font_big)
    draw.text((70, 300), title, fill="#1d1f1f", font=font_big)
    draw.text((70, 400), subtitle, fill="#4a5250", font=font)
    for i in range(14):
        y = 520 + i * 70
        draw.rounded_rectangle([70, y, 1170 - (i % 3) * 180, y + 28], radius=10, fill="#e3e8e5")
    draw.text((70, 1600), "DOCUMENTO FICTÍCIO — AMBIENTE DE DEMONSTRAÇÃO", fill="#208c01", font=font)
    img.save(path, "JPEG", quality=82)
    return path.stat().st_size


def main() -> None:
    if get_settings().app_env == "production":
        raise SystemExit("Recusado: este script só roda fora da produção.")

    rng = random.Random(20261208)
    db = SessionLocal()
    now = datetime.now(timezone.utc)
    device_id = str(uuid.UUID(int=rng.getrandbits(128)))

    try:
        if db.query(Project).filter(Project.name == PROJECT_NAME).first():
            print("Projeto de demonstração já existe. Nada a fazer.")
            return

        project = Project(
            name=PROJECT_NAME,
            municipality="Macapá",
            state="AP",
            neighborhood="Jardim das Palmeiras",
            reurb_type="REURB-S",
            status="em_execucao",
            administrative_process_number="DEMO-0001/2026",
            legal_basis="Lei nº 13.465/2017 e Decreto nº 9.310/2018",
            estimated_area_ha=1.6,
            estimated_lots=48,
            promoter="Prefeitura Municipal (exemplo)",
            technical_responsible="Amazonika Engenharia",
            notes="Projeto fictício para demonstração da plataforma.",
        )
        db.add(project)
        db.flush()

        storage = Path("storage/documents") / str(project.id)
        seal_seq = 1
        counts = {"lots": 0, "seals": 0, "social": 0, "physical": 0, "docs": 0}

        for b_index, block in enumerate(BLOCKS):
            bx = (b_index % 2) * (LOTS_PER_SIDE * LOT_W + STREET)
            by = (b_index // 2) * (2 * LOT_D + STREET)
            for row in range(2):
                for col in range(LOTS_PER_SIDE):
                    number = row * LOTS_PER_SIDE + col + 1
                    code = f"Q{block}-L{number:02d}"
                    ring, pts = lot_polygon(
                        bx + col * LOT_W, by + row * LOT_D, LOT_W, LOT_D, 0.6, rng
                    )
                    area, perimeter = shoelace(pts)
                    cx = sum(p[0] for p in ring[:-1]) / 4
                    cy = sum(p[1] for p in ring[:-1]) / 4

                    roll = rng.random()
                    review = (
                        "apto" if roll < 0.55 else "em_revisao" if roll < 0.85 else "inconsistente"
                    )
                    technical = {
                        "apto": "apto_para_pecas",
                        "em_revisao": "em_revisao",
                        "inconsistente": "inconsistente",
                    }[review]
                    wkt = "MULTIPOLYGON(((" + ", ".join(f"{x} {y}" for x, y in ring) + ")))"

                    lot = Lot(
                        project_id=project.id,
                        code=code,
                        block=f"Quadra {block}",
                        area_m2=round(area, 2),
                        perimeter_m=round(perimeter, 2),
                        status="vetorizado",
                        needs_review=review != "apto",
                        geom=f"SRID=4326;{wkt}",
                        geometry_geojson={"type": "MultiPolygon", "coordinates": [[ring]]},
                        centroid_latitude=cy,
                        centroid_longitude=cx,
                        geospatial_source="Ortomosaico de drone (exemplo)",
                        geospatial_accuracy_m=0.05,
                        lot_review_status=review,
                        technical_status=technical,
                        is_ready_for_technical_documents=review == "apto",
                        revision_notes=(
                            "Divisa de fundo diverge da ocupação observada em campo."
                            if review == "inconsistente"
                            else None
                        ),
                        approved_at=now - timedelta(days=rng.randint(1, 20)) if review == "apto" else None,
                    )
                    db.add(lot)
                    db.flush()
                    counts["lots"] += 1

                    if rng.random() < 0.12:
                        continue  # lote ainda sem selagem

                    seal_code = f"AMZ-{seal_seq:04d}"
                    seal_seq += 1
                    service = rng.choices(
                        ["atendido", "morador_ausente", "revisita", "recusa"], [80, 9, 8, 3]
                    )[0]
                    unit_type = rng.choices(["casa", "ponto_comercial", "terreno_vazio"], [85, 10, 5])[0]
                    use = {"casa": "residencial", "ponto_comercial": "comercial", "terreno_vazio": "sem_uso"}[unit_type]
                    informant = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
                    created = now - timedelta(days=rng.randint(3, 40), minutes=rng.randint(0, 600))
                    seal = Seal(
                        project_id=project.id,
                        lot_id=lot.id,
                        seal_code=seal_code,
                        lot_code=code,
                        situation="ocupado" if unit_type != "terreno_vazio" else "vazio",
                        resident_present=service == "atendido",
                        dwelling_occupied=unit_type != "terreno_vazio",
                        service_status=service,
                        unit_type=unit_type,
                        property_use=use,
                        informant_name=informant,
                        informant_phone=f"9698{rng.randint(1000000, 9999999)}",
                        informant_relationship=rng.choice(["responsavel", "conjuge", "filho"]),
                        revisit_required=service in ("morador_ausente", "revisita"),
                        geo_link_status="confirmado" if review == "apto" else "requer_conferencia",
                        needs_rtk_validation=review == "inconsistente",
                        latitude=cy,
                        longitude=cx,
                        gps_accuracy=round(rng.uniform(2.5, 6.0), 1),
                        geom=f"SRID=4326;POINT({cx} {cy})",
                        source_local_id=str(uuid.uuid4()),
                        source_device_id=device_id,
                        client_created_at=created,
                        client_updated_at=created,
                        server_received_at=created + timedelta(hours=2),
                    )
                    db.add(seal)
                    db.flush()
                    counts["seals"] += 1

                    if service != "atendido" or unit_type == "terreno_vazio":
                        continue

                    name = f"{rng.choice(FIRST)} {rng.choice(LAST)} {rng.choice(LAST)}"
                    social = SocialRegistration(
                        project_id=project.id,
                        seal_id=seal.id,
                        seal_code=seal_code,
                        responsible_name=name,
                        responsible_cpf=fake_cpf(rng),
                        responsible_rg=str(rng.randint(100000, 999999)),
                        issuing_agency="SSP/AP",
                        phone=f"9699{rng.randint(1000000, 9999999)}",
                        marital_status=rng.choice(["solteiro", "casado", "uniao_estavel", "viuvo"]),
                        profession=rng.choice(PROFESSIONS),
                        household_members=rng.randint(1, 7),
                        family_income=float(rng.choice([800, 1200, 1412, 1800, 2400, 3100])),
                        receives_social_program=rng.random() < 0.55,
                        social_program="Bolsa Família" if rng.random() < 0.5 else None,
                        occupation_years=rng.randint(2, 35),
                        occupation_type=rng.choice(["posse", "compra_venda", "heranca", "cedido"]),
                        possession_document=rng.choice(
                            ["recibo_compra_venda", "declaracao_posse", "contrato_compra_venda", "nenhum"]
                        ),
                        owns_other_property=False,
                        has_conflict=rng.random() < 0.05,
                    )
                    db.add(social)
                    db.flush()
                    counts["social"] += 1

                    db.add(
                        PhysicalRegistration(
                            project_id=project.id,
                            seal_id=seal.id,
                            seal_code=seal_code,
                            property_type=unit_type,
                            property_use=use,
                            wall_material=rng.choice(["alvenaria", "madeira", "mista"]),
                            roof_type=rng.choice(["telha_fibrocimento", "telha_ceramica", "laje"]),
                            floor_type=rng.choice(["cimento", "ceramica", "madeira"]),
                            floors=1 if rng.random() < 0.85 else 2,
                            rooms=rng.randint(2, 6),
                            bathrooms=rng.randint(1, 2),
                            has_energy=True,
                            has_water=rng.random() < 0.8,
                            has_sewage=rng.random() < 0.3,
                            has_bathroom=True,
                            habitability_condition=rng.choice(["boa", "boa", "regular", "precaria"]),
                            risk_area=False,
                            flood_prone=rng.random() < 0.15,
                        )
                    )
                    counts["physical"] += 1

                    doc_types = [("rg_frente", "RG (frente)"), ("cpf", "CPF"),
                                 ("comprovante_residencia", "Comprovante de residência")]
                    if social.possession_document != "nenhum":
                        doc_types.append(("documento_posse", "Documento de posse"))
                    for doc_type, label in doc_types:
                        stored = f"{seal_code}_{doc_type}.jpg"
                        path = storage / seal_code / stored
                        size = sample_document(path, label, f"{name} · selo {seal_code}")
                        validated = review == "apto" and rng.random() < 0.85
                        db.add(
                            Document(
                                project_id=project.id,
                                lot_id=lot.id,
                                seal_id=seal.id,
                                social_registration_id=social.id,
                                seal_code=seal_code,
                                document_type=doc_type,
                                file_path=str(path),
                                original_filename=stored,
                                stored_filename=stored,
                                mime_type="image/jpeg",
                                file_size_bytes=size,
                                validated=validated,
                                document_status="validado" if validated else "pendente",
                                validated_at=now if validated else None,
                                source_local_id=str(uuid.uuid4()),
                                source_device_id=device_id,
                                client_created_at=created,
                                server_received_at=created + timedelta(hours=2),
                            )
                        )
                        counts["docs"] += 1

        db.commit()
        print(f"Projeto de demonstração criado: {project.id}")
        print(
            f"{counts['lots']} lotes, {counts['seals']} selagens, {counts['social']} cadastros sociais, "
            f"{counts['physical']} físicos, {counts['docs']} documentos."
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
