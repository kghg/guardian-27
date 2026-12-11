"""Scenario calculator, not measured energy or provider pricing."""
import argparse,json,math

def estimate(watts,hours,tariff,devices=1,days=30):
    if any(not math.isfinite(v) or v<0 for v in (watts,hours,tariff,devices,days)) or hours>24 or devices<1:raise ValueError('invalid assumptions')
    kwh=watts/1000*hours*days*devices
    return {'additional_kwh':round(kwh,6),'electricity_cost':round(kwh*tariff,6),'api_inference_cost':0,'devices':devices,'days':days,'extra_watts':watts,'hours_per_day':hours,'tariff_per_kwh':tariff}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--watts',type=float,required=True);p.add_argument('--hours',type=float,default=4);p.add_argument('--tariff',type=float,required=True);p.add_argument('--devices',type=int,default=1);p.add_argument('--days',type=int,default=30);a=p.parse_args();print(json.dumps(estimate(a.watts,a.hours,a.tariff,a.devices,a.days),indent=2))
