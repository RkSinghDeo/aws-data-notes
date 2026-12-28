---
date: 2026-12-28
---

# list_objects_v2 stops at 1,000 keys and does not raise

The worker Lambda in my serverless-data-api repo copies every object under a
prefix. It calls `list_objects_v2` once and loops over `Contents`. That works
in every test I had, because none of them put more than a handful of keys
under a prefix. S3 returns at most 1,000 keys per call, and when there are
more it just sets `IsTruncated` to true and hands back a
`NextContinuationToken`. No error, no warning. The job would report success
with a partial copy.

The fix is to let boto3 follow the token for you with a paginator. It calls
`list_objects_v2` again with `ContinuationToken` until `IsTruncated` is
false. The snippet below runs without AWS: botocore's `Stubber` plays two
pages, the first one truncated.

```python
import boto3
from botocore.stub import Stubber

s3 = boto3.client("s3", region_name="us-east-1",
                  aws_access_key_id="x", aws_secret_access_key="x")
page1 = {"IsTruncated": True, "NextContinuationToken": "t1", "KeyCount": 1000,
         "Contents": [{"Key": f"raw/{i:04}.json"} for i in range(1000)]}
page2 = {"IsTruncated": False, "KeyCount": 500,
         "Contents": [{"Key": f"raw/{i:04}.json"} for i in range(1000, 1500)]}

with Stubber(s3) as stub:
    stub.add_response("list_objects_v2", page1, {"Bucket": "b", "Prefix": "raw/"})
    one_call = s3.list_objects_v2(Bucket="b", Prefix="raw/")
assert len(one_call["Contents"]) == 1000 and one_call["IsTruncated"]

with Stubber(s3) as stub:
    stub.add_response("list_objects_v2", page1, {"Bucket": "b", "Prefix": "raw/"})
    stub.add_response("list_objects_v2", page2,
                      {"Bucket": "b", "Prefix": "raw/", "ContinuationToken": "t1"})
    pages = s3.get_paginator("list_objects_v2").paginate(Bucket="b", Prefix="raw/")
    keys = [o["Key"] for page in pages for o in page.get("Contents", [])]
    stub.assert_no_pending_responses()
assert len(keys) == 1500
```

Gotcha: an empty prefix comes back with no `Contents` key at all, not an
empty list. That is why the loop uses `page.get("Contents", [])`. Indexing
`page["Contents"]` raises `KeyError` on the one case you most want to handle
cleanly, an empty input folder.

Docs: [S3 client list_objects_v2, botocore reference](https://docs.aws.amazon.com/botocore/latest/reference/services/s3/client/list_objects_v2.html)
