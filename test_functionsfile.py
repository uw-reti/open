# test_pdsystems.py

import unittest
import numpy as np

from functionsfile import PDSystems

class TestPDSystems(unittest.TestCase):

    def setUp(self):
        """Create a fresh PDSystems object before each test."""
        inputs={}
        inputs["operating_time"]=20
        inputs["commission_time"]=1

        inputs["design_cost"]=1000
        inputs["build_cost"]=2000
        inputs["target_design_cost"] = 1000
        inputs["target_build_cost"] = 2000
        inputs["revenue_per_year"]=100
        inputs["om_per_year"]=50
        inputs["target_ipd_cost"] = 3000

        inputs["discount_rate"]=0.08
        inputs["contingency"]=0.1
        inputs["profit_margin"]=0.1
        inputs["ipd_contingency"] = 0.1
        inputs["ld_rate"] = 0.05
        inputs["gov_ITC"] = 0
        inputs["gov_PTC"] = 0

        inputs["actual_design_progress"]=[25,50,75,100]
        inputs["actual_build_progress"]=[25,50,75,100]
        inputs["target_design_progress"]=[25,50,75,100]
        inputs["target_build_progress"]=[25,50,75,100]

        inputs["percent_design"] = {"vendor": 0.2, "AE": 0.8, "constructor": 0, "utility": 0, "government": 0}
        inputs["percent_build"]  = {"vendor": 0.1, "AE": 0.4, "constructor": 0.5, "utility": 0, "government": 0}
        inputs["percent_OM_to"]={"vendor": 0, "AE":0, "constructor":0, "utility":1, "government": 0}
        inputs["percent_revenue_to"]={"vendor": 0, "AE":0, "constructor":0, "utility":1, "government": 0}
        inputs["percent_pool_to"] = {"vendor": 0.1, "AE": 0.1, "constructor": 0.3, "utility": 0.5, "government": 0}
        inputs["actors"] = ["vendor", "AE", "constructor", "utility", "government"]
        self.inputs = inputs
        self.pd = PDSystems(inputs)

    def tearDown(self):
        pass



    def test_completion_index(self):
        full_progress_array = np.array([0,10,20,100,10,20,50,100])
        result = self.pd.completion_index(full_progress_array) 
        expected = 3
        self.assertEqual(result, expected)
    
    def test_completion_index_for_non_completion(self): 
        full_progress_array = np.array([0,10,20,30,40,50])
        result = self.pd.completion_index(full_progress_array)
        expected = None
        self.assertEqual(result, expected)
    
    def test_build_completion_payout_year(self):
        
        #actual_build_progress = [25,50,75,100], completes at idx=3
        #actual_design_time = len(actual_design_progress) = 4
        #idx=3, frac= (3+1)/4=1, year_within= ceil(1*actual_build_time)= max(1,4) = 4
        #payout_year = actual_design_time(4) + year_within(4) = 8
        actual_build_progress = np.array([25,50,75,100])
        actual_design_progress = np.array([25,50,75,100])
        actual_design_time = len(actual_design_progress)
        actual_build_time = len(actual_build_progress)
        result = self.pd.build_completion_payout_year(actual_build_progress,actual_design_time,actual_build_time)

        expected = 8
        self.assertEqual(result, expected)
    
    def test_returns_none_of_build_never_completes(self):
        actual_build_progress = np.array([25,50,75])
        actual_design_progress = np.array([25,50,75,100])
        actual_design_time = len(actual_design_progress)
        actual_build_time = len(actual_build_progress)
        result = self.pd.build_completion_payout_year(actual_build_progress,actual_design_time,actual_build_time)
        expected = None
        self.assertEqual(result, expected)

    def test_distribute_progress_costs_land_in_correct_years(self):
        full_progress_array = np.array([50,100])
        result = self.pd.distribute_progress_costs(full_progress_array, phase_cost= 100, phase_start=0,phase_length = 2, shares = {"vendor": 0.5, "AE": 0.5})
        expected = {"vendor": [25.0, 25.0], "AE": [25.0, 25.0]} # delta_cum_progress*phase_cost*share, 0.5 * 100 * 0.5

        self.assertAlmostEqual(result["vendor"][0], expected["vendor"][0])
        self.assertAlmostEqual(result["vendor"][1], expected["vendor"][1])
        self.assertAlmostEqual(result["AE"][0], expected["AE"][0])
        self.assertAlmostEqual(result["AE"][1], expected["AE"][1])
    

    def test_distribute_progress_payments_land_in_correct_years(self):
        full_progress_array = np.array([50,100])
        result = self.pd.distribute_progress_payments(full_progress_array, phase_cost= 100, phase_start=0,phase_length = 2, shares = {"vendor": 0.5, "AE": 0.5})
        expected = {"vendor": [25.0, 25.0], "AE": [25.0, 25.0]} # delta_cum_progress*phase_cost*share, 0.5 * 100 * 0.5

        self.assertAlmostEqual(result["vendor"][0], expected["vendor"][0])
        self.assertAlmostEqual(result["vendor"][1], expected["vendor"][1])
        self.assertAlmostEqual(result["AE"][0], expected["AE"][0])
        self.assertAlmostEqual(result["AE"][1], expected["AE"][1])
    


    """Fixed-price tests"""

    def test_NPV_for_fixed_price(self):
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": 26.1175,
        "AE": 104.4701,
        "constructor": 55.3223,
        "utility": -2129.5987,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost plus tests"""
    
    def test_NPV_for_cost_plus(self):
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 31.0319,
        "AE": 124.1274,
        "constructor": 65.7318,
        "utility": -2164.5799,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_NPV_for_IPD_(self):
        self.pd.ipd()
        expected_NPV = {
        "vendor": 36.3114,
        "AE": 36.3114,
        "constructor": 108.9341,
        "utility": -2125.2456,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Comparing total NPVs across"""
    def test_sum_of_NPVs_for_each_contract(self):
        self.pd.fixed_price()
        fp_total = sum(self.pd.NPV.values())

        self.setUp()
        self.pd.cost_plus()
        cp_total = sum(self.pd.NPV.values())

        self.setUp()
        self.pd.ipd()
        ipd_total = sum(self.pd.NPV.values())

        self.assertAlmostEqual(fp_total,cp_total,places = 3)
        self.assertAlmostEqual(fp_total,ipd_total,places = 3)
        
    """Delayed build schedule below liquid damages cap"""
    """Fixed-price tests"""

    def test_NPV_for_fixed_price_delayed(self):
        self.inputs["actual_build_progress"]=[25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": 15.1481,
        "AE": 60.5922,
        "constructor": 0.4750,
        "utility": -2026.5837,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost plus tests"""
    
    def test_NPV_for_cost_plus_delayed(self):
        self.inputs["actual_build_progress"]=[25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 29.3571,
        "AE": 117.4283,
        "constructor": 61.8293,
        "utility": -2158.9831,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_NPV_for_IPD_delayed(self):
        self.inputs["actual_build_progress"]=[25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 34.7106,
        "AE": 34.7106,
        "constructor": 104.1317,
        "utility": -2123.9212,
         }

    """Delayed build schedule above liquid damages cap"""
    """Fixed-price tests"""

    def test_NPV_for_fixed_price_delayed_above_cap(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": 14.0843,
        "AE": 56.3370,
        "constructor": -4.8441,
        "utility": -1896.3367,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost plus tests"""
    
    def test_NPV_for_cost_plus_delayed_above_cap(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 26.4202,
        "AE": 105.6807,
        "constructor": 51.6162,
        "utility": -2014.4767,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_NPV_for_IPD_delayed_above_cap(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 31.8559,
        "AE": 31.8559,
        "constructor": 95.5677,
        "utility": -1990.0391,
         }
        
    """Build overbudget """
    """Fixed-price tests"""

    def test_NPV_for_fixed_price_overbudget(self):
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": -0.1752,
        "AE": -0.7008,
        "constructor": -76.1414,
        "utility": -2129.5987,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost plus tests"""
    
    def test_NPV_for_cost_plus_delayed_overbudget(self):
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 33.6611,
        "AE": 134.6445,
        "constructor": 78.8782,
        "utility": -2453.7999,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_NPV_for_IPD_delayed_overbudget(self):
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 14.7006,
        "AE": 14.7006,
        "constructor": 44.1018,
        "utility": -2280.1191,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)


    """Delayed build schedule above liquid damages cap and over budget"""
    """Fixed-price tests"""

    def test_NPV_for_fixed_price_delayed_above_cap_overbudget(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": -8.8563,
        "AE": -35.4252,
        "constructor": -119.54679,
        "utility": -1896.3367,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost plus tests"""
    
    def test_NPV_for_cost_plus_delayed_above_cap_overbudget(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 28.4848,
        "AE": 113.9393,
        "constructor": 61.9395,
        "utility": -2264.5286,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_NPV_for_IPD_delayed_above_cap_overbudget(self):
        self.inputs["actual_build_progress"]=[10,20,25,50,75,85,100]
        self.inputs["build_cost"]= 2400
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 14.7006,
        "AE": 14.7006,
        "constructor": 44.1018,
        "utility": -2133.6679,
         }
        
        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)



    """Investment tax credit test"""
    
    """ITC for Fixed-price tests"""
    def test_ITC_NPV_for_fixed_price(self):
        self.inputs["gov_ITC"]= 0.30
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": 26.1175,
        "AE": 104.4701,
        "constructor": 55.3223,
        "utility": -1679.3746,
        "government": -450.2241,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """ITC Cost plus tests"""
    
    def test_ITC_NPV_for_cost_plus(self):
        self.inputs["gov_ITC"]= 0.30
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 31.0319,
        "AE": 124.1274,
        "constructor": 65.7318,
        "utility": -1714.3558,
        "government": -450.2241,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """ITC for IPD test"""
    def test_ITC_NPV_for_IPD_(self):
        self.inputs["gov_ITC"]= 0.30
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 36.3114,
        "AE": 36.3114,
        "constructor": 108.9341,
        "utility":-1675.0215,
        "government": -450.2241,
         }
    
        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)        


    """Production tax credit test"""

    """Fixed-price test"""
    def test_PTC_NPV_for_fixed_price(self):
        self.inputs["gov_PTC"]= 50
        self.pd = PDSystems(self.inputs)
        self.pd.fixed_price()
        expected_NPV = {
        "vendor": 26.1175,
        "AE": 104.4701,
        "constructor": 55.3223,
        "utility":-1948.3363,
        "government": 0,
         }
        
        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)
    
    """Cost-plus test"""
    def test_PTC_NPV_for_cost_plus(self):
        self.inputs["gov_PTC"]= 50
        self.pd = PDSystems(self.inputs)
        self.pd.cost_plus()
        expected_NPV = {
        "vendor": 31.0319,
        "AE": 124.1274,
        "constructor": 65.7318,
        "utility":-1983.3175,
        "government": 0,
         }
        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)

    """IPD test"""
    def test_PTC_NPV_for_IPD(self):
        self.inputs["gov_PTC"]= 50
        self.pd = PDSystems(self.inputs)
        self.pd.ipd()
        expected_NPV = {
        "vendor": 36.3114,
        "AE": 36.3114,
        "constructor": 108.9341,
        "utility":-1943.9832,
        "government": 0,
         }

        for actor, expected in expected_NPV.items():
            self.assertAlmostEqual(self.pd.NPV[actor], expected, places=3)


if __name__ == "__main__":
    unittest.main()
