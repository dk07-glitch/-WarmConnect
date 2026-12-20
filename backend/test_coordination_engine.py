import unittest
from coordination_engine import choose_volunteer, coordinate, complete_assignment, remaining_donations

class CoordinationTests(unittest.TestCase):
    def setUp(self):
        self.volunteers=[dict(id="a",name="Demo Volunteer A",city="Coimbatore",skills=["Distribution"],availability=["Morning"],capacity=2,createdAt="1"),
                         dict(id="b",name="Demo Volunteer B",city="Coimbatore",skills=["Distribution"],availability=["Morning"],capacity=2,createdAt="2"),
                         dict(id="c",name="Demo Volunteer C",city="Coimbatore",skills=["Packing"],availability=["Evening"],capacity=3,createdAt="3")]
        self.donations=[dict(id="d",quantity=20,item="Blankets",city="Coimbatore",status="Pending")]
        self.requests=[dict(id="r",requiredQuantity=40,availableStock=10)]
    def matcher(self,donation,requests):
        q=min(donation["quantity"],requests[0]["requiredQuantity"]-requests[0]["availableStock"])
        return {"eligibleRequests":int(q>0),"weather":{"status":"available","temperature":22.5},
                "matches":[{"requestId":"r","organization":"Demo Shelter","recommendedQuantity":q,"priorityScore":80,"urgency":"Critical"}] if q>0 else []}
    def test_hard_constraints_and_workload(self):
        self.assertEqual(choose_volunteer(self.volunteers,[],"Coimbatore","Distribution","Morning")[0]["id"],"a")
        busy=[dict(volunteerId="a",status="Assigned")]
        self.assertEqual(choose_volunteer(self.volunteers,busy,"Coimbatore","Distribution","Morning")[0]["id"],"b")
        self.assertIsNone(choose_volunteer(self.volunteers,[],"Delhi","Distribution","Morning")[0])
        self.assertIsNone(choose_volunteer(self.volunteers,[],"Coimbatore","Distribution","Evening")[0])
        self.assertIsNone(choose_volunteer(self.volunteers,[],"Coimbatore","Transport","Morning")[0])
        self.assertIsNone(choose_volunteer(self.volunteers,busy*2+[dict(volunteerId="b",status="Assigned")]*2,"Coimbatore","Distribution","Morning")[0])
    def test_allocation_and_duplicate_protection(self):
        p=coordinate("d","Distribution","Morning",self.donations,self.requests,self.volunteers,[],100,self.matcher)
        self.assertEqual(len(p["trace"]),4)
        self.assertEqual(len(p["assignments"]),1)
        a=p["assignments"][0]
        self.assertEqual(a["quantity"],20)
        self.assertEqual(a["volunteerId"],"a")
        self.assertEqual(remaining_donations(self.donations,[a])[0]["remainingQuantity"],0)
        p2=coordinate("d","Distribution","Morning",self.donations,self.requests,self.volunteers,[a],100,self.matcher)
        self.assertEqual(p2["assignments"],[])
    def test_completed_cert_and_capacity(self):
        p=coordinate("d","Distribution","Morning",self.donations,self.requests,self.volunteers,[],100,self.matcher)
        a=p["assignments"][0]
        c=complete_assignment(a)
        self.assertEqual(c["status"],"Completed")
        self.assertTrue(c["certificateId"].startswith("WC-DEMO-"))
        self.assertEqual(complete_assignment(c),c)
        self.assertEqual(remaining_donations(self.donations,[c])[0]["remainingQuantity"],0)
    def test_no_eligible_volunteers(self):
        p=coordinate("d","Distribution","Evening",self.donations,self.requests,self.volunteers,[],100,self.matcher)
        self.assertEqual(p["assignments"],[])
        self.assertIn("No eligible volunteer",p["message"])
if __name__=="__main__": unittest.main()
