#!/usr/bin/env python
"""약물 이름 또는 SMILES를 확인해 results/<이름>/input.json 으로 저장한다.

이 스크립트는 입력을 준비할 뿐, AiZynthFinder나 Parrot을 실행하지 않는다.
SMILES 파싱과 정규화에는 RDKit이 필요하다. 이름 검색에는 인터넷 연결이 필요하다.

사용:
    python prepare_input.py --name propranolol
    python prepare_input.py --smiles "CC(C)NCC(O)COc1cccc2ccccc12"
    python prepare_input.py --name propranolol --name-ko 프로프라놀롤 --smiles "CC(C)NCC(O)COc1cccc2ccccc12"
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from rdkit import Chem

PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
PROJECT_ROOT = Path(__file__).resolve().parents[3]
RESULTS = PROJECT_ROOT / "results"


class InputError(RuntimeError):
    """입력을 확인하거나 PubChem에서 구조를 가져올 수 없을 때 발생한다."""


def canonicalize(smiles):
    """SMILES를 RDKit으로 읽고 정규형으로 바꾼다."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise InputError("SMILES를 RDKit으로 읽지 못했다. 구조식을 확인한다.")
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)


def pubchem_json(path):
    """PubChem PUG REST에서 JSON을 가져온다."""
    request = Request(
        PUBCHEM + path,
        headers={"User-Agent": "organic-synthesis-project/1.0", "Accept": "application/json"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        if error.code == 404:
            raise InputError("PubChem에서 입력한 이름 또는 구조를 찾지 못했다.") from error
        raise InputError("PubChem 요청에 실패했다 (HTTP %d)." % error.code) from error
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        raise InputError("PubChem에 연결하거나 응답을 읽지 못했다: %s" % error) from error


def pubchem_structures(name):
    """이름에 해당하는 PubChem 구조 후보를 가져온다."""
    encoded_name = quote(name, safe="")
    cids_data = pubchem_json("/compound/name/%s/cids/JSON" % encoded_name)
    cids = cids_data.get("IdentifierList", {}).get("CID", [])
    if not cids:
        raise InputError("PubChem에서 이름에 해당하는 화합물을 찾지 못했다.")
    if len(cids) > 20:
        raise InputError("이름 검색 결과가 너무 많다. 더 구체적인 이름이나 SMILES를 입력한다.")

    cid_path = ",".join(str(cid) for cid in cids)
    properties = pubchem_json("/compound/cid/%s/property/SMILES/JSON" % cid_path)
    return properties.get("PropertyTable", {}).get("Properties", [])


def resolve_smiles(name, supplied_smiles):
    """이름으로 구조를 찾고, 사용자가 준 구조가 있으면 일치 여부를 확인한다."""
    structures = pubchem_structures(name)
    valid = []
    for entry in structures:
        candidate = entry.get("SMILES")
        if candidate:
            try:
                valid.append(canonicalize(candidate))
            except InputError:
                continue
    if not valid:
        raise InputError("PubChem 이름 검색 결과에서 읽을 수 있는 SMILES를 찾지 못했다.")

    if supplied_smiles:
        requested = canonicalize(supplied_smiles)
        if requested not in valid:
            raise InputError("입력한 이름과 SMILES 구조가 PubChem 검색 결과에서 일치하지 않는다.")
        return requested

    unique = sorted(set(valid))
    if len(unique) != 1:
        raise InputError("이 이름에 여러 구조가 연결되어 있다. 이름과 SMILES를 함께 입력해 대상을 확인한다.")
    return unique[0]


def safe_name(name, smiles):
    """결과 폴더와 예시 input.json에 쓸 이름을 만든다."""
    if name:
        slug = re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")
        if slug:
            return slug
    digest = hashlib.sha256(smiles.encode("utf-8")).hexdigest()[:10]
    return "compound-" + digest


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", help="약물 이름 (영어 또는 한국어)")
    parser.add_argument("--name-ko", help="보고서에 표시할 한국어 이름")
    parser.add_argument("--smiles", help="약물의 SMILES 구조식")
    args = parser.parse_args()

    name = " ".join(args.name.split()) if args.name else ""
    name_ko = " ".join(args.name_ko.split()) if args.name_ko else ""
    supplied_smiles = args.smiles.strip() if args.smiles else ""
    if not name and not supplied_smiles:
        parser.error("--name 또는 --smiles 중 하나 이상을 입력한다.")
    if args.name_ko and not name:
        parser.error("--name-ko를 쓸 때는 --name도 입력한다.")

    try:
        if name:
            smiles = resolve_smiles(name, supplied_smiles)
        else:
            smiles = canonicalize(supplied_smiles)
    except InputError as error:
        print("입력 오류:", error, file=sys.stderr)
        return 2

    slug = safe_name(name, smiles)
    if not name_ko and re.search(r"[가-힣]", name):
        name_ko = name
    data = {"name": slug, "name_ko": name_ko, "smiles": smiles}
    result_dir = RESULTS / slug
    input_path = result_dir / "input.json"

    if result_dir.exists():
        print("결과 폴더가 이미 있어 덮어쓰지 않았다:", result_dir, file=sys.stderr)
        return 2

    try:
        result_dir.mkdir(parents=True)
        input_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except OSError as error:
        print("파일 저장에 실패했다:", error, file=sys.stderr)
        return 2

    print("입력을 확인해 저장했다:", input_path)
    print("name:", slug)
    print("SMILES:", smiles)
    print("AI 모델은 실행하지 않았다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
