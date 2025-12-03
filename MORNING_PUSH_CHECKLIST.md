# Morning Push Checklist

## Step 1: Clear Git Lock (if needed)
```bash
rm -f .git/index.lock
```

## Step 2: Set Remote URL with Token
```bash
git remote set-url wnsp-hub "https://x-access-token:${GITHUB_TOKEN}@github.com/nexusosdaily-code/WNSP-P2P-Hub.git"
```

## Step 3: Add, Commit, Push
```bash
git add -A && git commit -m "Governance framework v1.0.0 - Fork Covenant established" && git push wnsp-hub main
```

## Step 4: Create GitHub Release

1. Go to: `github.com/nexusosdaily-code/WNSP-P2P-Hub/releases`
2. Click **"Create a new release"**
3. Tag: `v1.0.0`
4. Title: `NexusOS Governance Framework v1.0.0`
5. Copy content from `GITHUB_RELEASE_v1.0.0.md`
6. Click **"Publish release"**

## Step 5: Post Announcement

Copy this to GitHub Discussions or wherever your community gathers:

---

**NexusOS Governance Framework v1.0.0 Released**

With 364+ clones in 48 hours, we've established formal governance to prevent fragmentation.

**All forks claiming NexusOS compatibility must now comply with the Fork Covenant:**
- Preserve Lambda Boson physics (Λ = hf/c²)
- Implement all 3 constitutional clauses
- Maintain BHLS floor ≥ 1,150 NXT/month
- Use 7-band spectral authority
- Include GPL v3.0 license

**WNSP v7.x is the official MAINLINE.**

Read the full governance docs: `governance/GOVERNANCE.md`

Forks that violate these requirements must NOT use the "NexusOS" name.

---

## Files Being Pushed

| File | Status |
|------|--------|
| README.md | Updated with governance banner |
| governance/GOVERNANCE.md | NEW |
| governance/VERSIONING.md | NEW |
| governance/FORK_COVENANT.md | NEW |
| governance/UPGRADE_PROTOCOL.md | NEW |
| governance/DEVELOPER_COUNCIL.md | UPDATED |
| mobile_api.py | UPDATED with governance endpoints |
| 100_Years_of_Discovery_WNSP_Timeline.docx | PRESERVED |
| GITHUB_RELEASE_v1.0.0.md | NEW (for release notes) |

---

**Total: ~33,690+ files ready to push**

Good luck! The governance framework is ready to protect NexusOS.
