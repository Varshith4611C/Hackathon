# cost_engine.py
from typing import List, Dict
from ..models.schemas import DamageDetection, CostEstimate, SeverityLevel
from ..config import config

class CostEngine:
    def __init__(self):
        self.base_costs = config.BASE_COST_MAPPING
        self.severity_multipliers = config.SEVERITY_MULTIPLIERS
        self.segment_factors = config.CAR_SEGMENT_FACTORS
    
    def calculate_cost(self, damages: List[DamageDetection], 
                      car_segment: str = "mid_size") -> CostEstimate:
        """Calculate total estimated repair cost"""
        
        if not damages:
            return self._zero_cost_estimate(car_segment)
        
        total_base_cost = 0
        cost_breakdown = {}
        
        # Group damages by type for better costing
        damage_groups = self._group_damages(damages)
        
        for damage_type, damage_list in damage_groups.items():
            # Get the highest severity in this group
            max_severity = max([d.severity for d in damage_list], 
                              key=lambda s: list(SeverityLevel).index(s))
            
            # Calculate cost for this damage type
            base = self.base_costs.get(damage_type.value, 5000)
            
            # Apply severity multiplier
            severity_mult = self.severity_multipliers[max_severity.value]
            
            # Apply quantity factor (if multiple damages of same type)
            quantity = len(damage_list)
            quantity_factor = 1.0 + (quantity - 1) * 0.7  # 70% for additional items
            
            # Calculate cost for this type
            type_cost = base * severity_mult * quantity_factor
            total_base_cost += type_cost
            cost_breakdown[damage_type.value] = type_cost
        
        # Get segment factor
        segment_factor = self.segment_factors.get(car_segment, 1.0)
        
        # Calculate overall severity multiplier (average weighted by cost)
        avg_severity_mult = self._calculate_avg_severity_multiplier(damages, cost_breakdown)
        
        # Final cost formula
        final_cost = total_base_cost * avg_severity_mult * segment_factor
        
        return CostEstimate(
            damages=damages,
            total_base_cost=round(total_base_cost, 2),
            severity_multiplier=round(avg_severity_mult, 2),
            car_segment_factor=segment_factor,
            final_cost=round(final_cost, 2),
            cost_breakdown=cost_breakdown
        )
    
    def _group_damages(self, damages: List[DamageDetection]) -> Dict:
        """Group damages by type"""
        groups = {}
        for damage in damages:
            if damage.damage_type not in groups:
                groups[damage.damage_type] = []
            groups[damage.damage_type].append(damage)
        return groups
    
    def _calculate_avg_severity_multiplier(self, damages: List[DamageDetection], 
                                          cost_breakdown: Dict) -> float:
        """Calculate weighted average severity multiplier"""
        if not damages:
            return 1.0
        
        total_weight = 0
        weighted_sum = 0
        
        for damage in damages:
            base = self.base_costs.get(damage.damage_type.value, 5000)
            mult = self.severity_multipliers[damage.severity.value]
            weight = base * len([d for d in damages if d.damage_type == damage.damage_type])
            
            weighted_sum += mult * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 1.0
    
    def _zero_cost_estimate(self, car_segment: str) -> CostEstimate:
        """Return zero cost estimate when no damages detected"""
        return CostEstimate(
            damages=[],
            total_base_cost=0,
            severity_multiplier=1.0,
            car_segment_factor=self.segment_factors.get(car_segment, 1.0),
            final_cost=0,
            cost_breakdown={}
        )