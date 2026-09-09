import pytest
from ideaos.errors import IdeaOSError
from ideaos.provenance import plan_revalidation
def request(): return {"schema":"ideaos.revalidation-request/v1","artifacts":[{"artifact_id":x,"artifact_kind":"test","revision_digest":"sha256:"+str(i)*64,"state":"CURRENT"} for i,x in enumerate(["source","expand","gate","decision","sibling"],1)],"dependencies":[{"artifact_id":"expand","depends_on":"source"},{"artifact_id":"gate","depends_on":"expand"},{"artifact_id":"decision","depends_on":"gate"}],"changed_artifact_ids":["expand"]}
def test_descendants_only_stale():
 r=plan_revalidation(request()); assert r["stale_artifact_ids"]==["decision","expand","gate"]; assert "sibling" in r["retained_artifact_ids"]; assert "source" in r["retained_artifact_ids"]
def test_cycle_blocks():
 d=request(); d["dependencies"].append({"artifact_id":"source","depends_on":"decision"})
 with pytest.raises(IdeaOSError): plan_revalidation(d)
