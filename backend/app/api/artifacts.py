from fastapi import APIRouter, HTTPException, Query, Request
from typing import Optional, Dict, Any
import uuid
import json
import os
from datetime import datetime

router = APIRouter()


class SimpleArtifactService:
    """Simple artifact service that doesn't depend on main.py"""
    
    def __init__(self):
        self.artifacts = {}
        self.data_dir = os.path.join(os.getcwd(), "data", "artifacts")
        os.makedirs(self.data_dir, exist_ok=True)
        self._load_artifacts()
    
    def _load_artifacts(self):
        """Load artifacts from disk"""
        index_file = os.path.join(self.data_dir, "index.json")
        if os.path.exists(index_file):
            try:
                with open(index_file, 'r') as f:
                    self.artifacts = json.load(f)
            except:
                self.artifacts = {}
    
    def _save_artifacts(self):
        """Save artifacts to disk"""
        index_file = os.path.join(self.data_dir, "index.json")
        with open(index_file, 'w') as f:
            json.dump(self.artifacts, f, indent=2)
    
    def generate(self, workspace_id: str, kind: str = "export", metadata: Dict = None) -> Dict[str, Any]:
        """Generate an artifact"""
        artifact_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        artifact = {
            "id": artifact_id,
            "workspace_id": workspace_id,
            "kind": kind,
            "created_at": timestamp,
            "status": "completed",
            "metadata": metadata or {}
        }
        
        # Save artifact
        self.artifacts[artifact_id] = artifact
        self._save_artifacts()
        
        # Create artifact file
        artifact_file = os.path.join(self.data_dir, f"{artifact_id}.json")
        with open(artifact_file, 'w') as f:
            json.dump(artifact, f, indent=2)
        
        return artifact
    
    def list(self, workspace_id: str = None, kind: str = None) -> list:
        """List artifacts with optional filters"""
        artifacts = list(self.artifacts.values())
        
        if workspace_id:
            artifacts = [a for a in artifacts if a.get("workspace_id") == workspace_id]
        if kind:
            artifacts = [a for a in artifacts if a.get("kind") == kind]
        
        return sorted(artifacts, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def get(self, artifact_id: str) -> Optional[Dict]:
        """Get a specific artifact"""
        return self.artifacts.get(artifact_id)
    
    def delete(self, artifact_id: str) -> bool:
        """Delete an artifact"""
        if artifact_id in self.artifacts:
            del self.artifacts[artifact_id]
            self._save_artifacts()
            
            # Delete file
            artifact_file = os.path.join(self.data_dir, f"{artifact_id}.json")
            if os.path.exists(artifact_file):
                os.remove(artifact_file)
            return True
        return False


# Create a singleton instance
_artifact_service = SimpleArtifactService()


@router.post("/artifacts/generate")
def generate_artifact(
    workspace_id: str = Query(..., description="Workspace ID"),
    kind: str = Query("export", description="Artifact kind"),
    metadata: Optional[str] = Query(None, description="Additional metadata as JSON string")
):
    """Generate an artifact for a workspace."""
    try:
        # Parse metadata if provided
        metadata_dict = {}
        if metadata:
            try:
                metadata_dict = json.loads(metadata)
            except:
                metadata_dict = {"raw": metadata}
        
        # Generate artifact
        result = _artifact_service.generate(
            workspace_id=workspace_id,
            kind=kind,
            metadata=metadata_dict
        )
        
        return result
        
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/artifacts")
def list_artifacts(
    workspace_id: Optional[str] = Query(None, description="Filter by workspace ID"),
    kind: Optional[str] = Query(None, description="Filter by artifact kind")
):
    """List all artifacts, optionally filtered."""
    try:
        artifacts = _artifact_service.list(
            workspace_id=workspace_id,
            kind=kind
        )
        return {
            "artifacts": artifacts,
            "total": len(artifacts),
            "filters": {
                "workspace_id": workspace_id,
                "kind": kind
            }
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/artifacts/{artifact_id}")
def get_artifact(artifact_id: str):
    """Get a specific artifact by ID."""
    try:
        artifact = _artifact_service.get(artifact_id)
        if not artifact:
            raise HTTPException(status_code=404, detail=f"Artifact {artifact_id} not found")
        return artifact
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.delete("/artifacts/{artifact_id}")
def delete_artifact(artifact_id: str):
    """Delete an artifact."""
    try:
        success = _artifact_service.delete(artifact_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Artifact {artifact_id} not found")
        return {"message": f"Artifact {artifact_id} deleted successfully", "success": True}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# Test endpoint to verify router is working
@router.get("/artifacts/test")
def test_artifacts_router():
    """Test endpoint to check if router is mounted."""
    return {
        "status": "ok",
        "message": "Artifacts router is working!",
        "timestamp": datetime.now().isoformat()
    }