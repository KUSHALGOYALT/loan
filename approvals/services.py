from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, List

from django.db import transaction

from .models import Block, Project, ChecklistItem, Department, RuleBucket, LoanRequest


@dataclass
class ParsedBlock:
    identifier: str
    area_sq_m: float
    geometry: Dict[str, Any]


class GeoJSONParserService:
    @staticmethod
    def parse_geojson_bytes(geojson_bytes: bytes) -> List[ParsedBlock]:
        """
        Parse GeoJSON and extract features as blocks.
        Expected format:
        {
          "type": "FeatureCollection",
          "features": [
            {
              "type": "Feature",
              "properties": {"identifier": "Block-A", "area": 1000},
              "geometry": {"type": "Polygon", "coordinates": [...]}
            }
          ]
        }
        """
        try:
            data = json.loads(geojson_bytes)
        except json.JSONDecodeError:
            return []
        
        if data.get("type") != "FeatureCollection":
            return []
        
        parsed_blocks: List[ParsedBlock] = []
        for idx, feature in enumerate(data.get("features", [])):
            if feature.get("type") != "Feature":
                continue
            
            properties = feature.get("properties", {})
            geometry = feature.get("geometry", {})
            
            # Extract identifier from properties or generate one
            identifier = properties.get("identifier") or properties.get("name") or f"Block-{idx+1}"
            
            # Extract area from properties or calculate (simplified - use shapely for real calc)
            area = properties.get("area") or properties.get("area_sq_m") or 0
            
            parsed_blocks.append(ParsedBlock(
                identifier=identifier,
                area_sq_m=float(area),
                geometry=geometry  # Store entire geometry object
            ))
        
        return parsed_blocks

    @staticmethod
    @transaction.atomic
    def generate_blocks_for_project(project: Project, parsed_blocks: List[ParsedBlock]) -> List[Block]:
        created_blocks: List[Block] = []
        for pb in parsed_blocks:
            block = Block.objects.create(
                project=project,
                identifier=pb.identifier,
                area_sq_m=pb.area_sq_m,
                geometry=pb.geometry,
            )
            created_blocks.append(block)
        return created_blocks


class ChecklistService:
    @staticmethod
    def set_item(project: Project, department: Department, key: str, value: Any, approve: bool = False) -> ChecklistItem:
        item, _ = ChecklistItem.objects.get_or_create(
            project=project, department=department, key=key
        )
        item.value = value
        if approve:
            item.is_approved = True
        item.save()
        return item


class RuleEvaluator:
    @staticmethod
    def evaluate(rules: Dict[str, Any], checklist: Dict[str, Any]) -> Dict[str, Any]:
        # A minimal evaluator supporting simple all/any conditions on equality and boolean truthiness
        # Example rules:
        # {"all": [ {"key": "land.clearance", "equals": true}, {"key": "finance.score", "gte": 700} ]}
        def eval_condition(cond: Dict[str, Any]) -> bool:
            key = cond.get("key")
            value = checklist.get(key)
            if "equals" in cond:
                return value == cond["equals"]
            if "gte" in cond:
                try:
                    return float(value) >= float(cond["gte"])
                except (TypeError, ValueError):
                    return False
            if "lte" in cond:
                try:
                    return float(value) <= float(cond["lte"])
                except (TypeError, ValueError):
                    return False
            return bool(value)

        if "all" in rules:
            result = all(eval_condition(c) for c in rules["all"])
        elif "any" in rules:
            result = any(eval_condition(c) for c in rules["any"])
        else:
            result = True
        return {"passed": result}


class ApprovalService:
    @staticmethod
    def gather_checklist_values(project: Project, department: Department) -> Dict[str, Any]:
        items = ChecklistItem.objects.filter(project=project, department=department)
        return {f"{i.key}": i.value for i in items}

    @staticmethod
    def evaluate_department_rules(project: Project, department: Department) -> Dict[str, Any]:
        try:
            bucket = department.rule_bucket
        except RuleBucket.DoesNotExist:
            return {"passed": True, "reason": "No rules defined"}
        checklist_values = ApprovalService.gather_checklist_values(project, department)
        return RuleEvaluator.evaluate(bucket.rules or {}, checklist_values)

    @staticmethod
    def approve_loan_request(loan_request: LoanRequest) -> Dict[str, Any]:
        # For demo, we require all departments with rules to pass
        departments = Department.objects.all()
        failures: List[str] = []
        for dept in departments:
            eval_result = ApprovalService.evaluate_department_rules(loan_request.project, dept)
            if not eval_result.get("passed", False):
                failures.append(dept.name)
        if failures:
            loan_request.status = "rejected"
            loan_request.remarks = f"Failed departments: {', '.join(failures)}"
            loan_request.save()
            return {"approved": False, "failures": failures}
        loan_request.status = "approved"
        loan_request.save()
        return {"approved": True}


