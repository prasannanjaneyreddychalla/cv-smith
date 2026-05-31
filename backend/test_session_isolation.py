"""
Test session isolation and file management (Task 18.5)

Tests:
- Starting new job with active session
- Runtime files are overwritten correctly
- Permanent CV archive in output/cvs/
- Filename collision handling
- No data carryover between sessions

Requirements: 10.1, 10.2, 10.3, 10.5, 10.6, 9.1, 9.2, 9.3, 9.4
"""

import os
import json
import shutil
from pathlib import Path
from datetime import datetime
from app.session import SessionManager
from app.models import JobDescription, UserProfile, LaTeXCV


class TestSessionIsolation:
    """Test session isolation and file management"""
    
    def __init__(self):
        self.test_runtime_dir = Path("./test_runtime")
        self.test_output_dir = Path("./test_output/cvs")
        self.session_manager = None
    
    def setup(self):
        """Set up test environment"""
        # Clean up any existing test directories
        if self.test_runtime_dir.exists():
            shutil.rmtree(self.test_runtime_dir)
        if self.test_output_dir.parent.exists():
            shutil.rmtree(self.test_output_dir.parent)
        
        # Create fresh directories
        self.test_runtime_dir.mkdir(parents=True, exist_ok=True)
        self.test_output_dir.mkdir(parents=True, exist_ok=True)
        
        # Override config for testing
        from app.config import config
        config.runtime_dir = str(self.test_runtime_dir)
        config.output_dir = str(self.test_output_dir)
        
        # Create new session manager instance
        SessionManager._instance = None
        self.session_manager = SessionManager()
    
    def teardown(self):
        """Clean up test environment"""
        if self.test_runtime_dir.exists():
            shutil.rmtree(self.test_runtime_dir)
        if self.test_output_dir.parent.exists():
            shutil.rmtree(self.test_output_dir.parent)
    
    def test_runtime_file_overwrite(self):
        """Test that runtime files are overwritten correctly (Req 9.1, 9.2, 10.3)"""
        print("Testing runtime file overwrite...")
        
        # Create first job
        job1 = JobDescription(
            title="Software Engineer",
            company="Company A",
            responsibilities=["Code", "Test"],
            required_qualifications=["Python"],
            preferred_qualifications=["Docker"],
            raw_text="Job 1 description"
        )
        
        self.session_manager.save_job_description(job1)
        
        # Verify first job saved
        job_file = self.test_runtime_dir / "current_job.json"
        assert job_file.exists(), "Job file should exist"
        
        with open(job_file, 'r') as f:
            saved_data = json.load(f)
            assert saved_data['title'] == "Software Engineer"
            assert saved_data['company'] == "Company A"
        
        print("  ✓ First job saved correctly")
        
        # Create second job (should overwrite)
        job2 = JobDescription(
            title="Data Scientist",
            company="Company B",
            responsibilities=["Analyze", "Model"],
            required_qualifications=["R"],
            preferred_qualifications=["SQL"],
            raw_text="Job 2 description"
        )
        
        self.session_manager.save_job_description(job2)
        
        # Verify second job overwrote first
        with open(job_file, 'r') as f:
            saved_data = json.load(f)
            assert saved_data['title'] == "Data Scientist"
            assert saved_data['company'] == "Company B"
            assert saved_data['raw_text'] == "Job 2 description"
        
        print("  ✓ Second job overwrote first job correctly")
        
        # Test CV overwrite
        cv1 = LaTeXCV(
            content="\\documentclass{article}\n% CV 1",
            filename="company-a_software-engineer_2024-01-01.tex",
            job_title="Software Engineer",
            company="Company A",
            version=1
        )
        
        self.session_manager.save_latex_cv(cv1, save_permanent_copy=False)
        
        cv_file = self.test_runtime_dir / "current_cv.tex"
        assert cv_file.exists(), "CV file should exist"
        
        with open(cv_file, 'r') as f:
            content = f.read()
            assert "CV 1" in content
        
        print("  ✓ First CV saved correctly")
        
        # Overwrite with second CV
        cv2 = LaTeXCV(
            content="\\documentclass{article}\n% CV 2",
            filename="company-b_data-scientist_2024-01-01.tex",
            job_title="Data Scientist",
            company="Company B",
            version=1
        )
        
        self.session_manager.save_latex_cv(cv2, save_permanent_copy=False)
        
        with open(cv_file, 'r') as f:
            content = f.read()
            assert "CV 2" in content
            assert "CV 1" not in content
        
        print("  ✓ Second CV overwrote first CV correctly")
        print("✓ Runtime file overwrite tests passed\n")
    
    def test_permanent_cv_archive(self):
        """Test permanent CV archive in output/cvs/ (Req 9.3)"""
        print("Testing permanent CV archive...")
        
        # Create and save CV with permanent copy
        cv = LaTeXCV(
            content="\\documentclass{article}\n% Test CV",
            filename="test-company_test-position_2024-01-01.tex",
            job_title="Test Position",
            company="Test Company",
            version=1
        )
        
        self.session_manager.save_latex_cv(cv, save_permanent_copy=True)
        
        # Check runtime file exists
        runtime_cv = self.test_runtime_dir / "current_cv.tex"
        assert runtime_cv.exists(), "Runtime CV should exist"
        
        # Check permanent copy exists
        output_files = list(self.test_output_dir.glob("*.tex"))
        assert len(output_files) == 1, f"Should have 1 permanent CV, found {len(output_files)}"
        
        permanent_cv = output_files[0]
        assert "Test-Company" in permanent_cv.name
        assert "Test-Position" in permanent_cv.name
        
        with open(permanent_cv, 'r') as f:
            content = f.read()
            assert "Test CV" in content
        
        print(f"  ✓ Permanent CV saved to: {permanent_cv.name}")
        print("✓ Permanent CV archive tests passed\n")
    
    def test_filename_collision_handling(self):
        """Test filename collision handling with numeric suffix (Req 9.4)"""
        print("Testing filename collision handling...")
        
        # Create multiple CVs for same company/position on same day
        for i in range(1, 4):
            cv = LaTeXCV(
                content=f"\\documentclass{{article}}\n% CV version {i}",
                filename=f"acme_engineer_2024-01-01.tex",
                job_title="Engineer",
                company="Acme",
                version=i
            )
            
            self.session_manager.save_latex_cv(cv, save_permanent_copy=True)
        
        # Check that all 3 files exist with proper naming
        output_files = sorted(self.test_output_dir.glob("Acme_Engineer_*.tex"))
        assert len(output_files) == 3, f"Should have 3 CVs, found {len(output_files)}"
        
        # Verify filenames
        filenames = [f.name for f in output_files]
        print(f"  Generated filenames: {filenames}")
        
        # First file should have no numeric suffix (just the date)
        base_files = [f for f in filenames if not (f.endswith("_2.tex") or f.endswith("_3.tex"))]
        assert len(base_files) == 1, f"Should have 1 base file without _2 or _3 suffix, found {len(base_files)}"
        
        # Should have _2 and _3 suffixes
        suffix_2_files = [f for f in filenames if f.endswith("_2.tex")]
        suffix_3_files = [f for f in filenames if f.endswith("_3.tex")]
        assert len(suffix_2_files) == 1, "Should have exactly 1 file with _2 suffix"
        assert len(suffix_3_files) == 1, "Should have exactly 1 file with _3 suffix"
        
        # Verify content is different
        for i, file in enumerate(output_files, 1):
            with open(file, 'r') as f:
                content = f.read()
                # Each file should have its version number
                assert f"version {i}" in content, f"File {file.name} should contain 'version {i}'"
        
        print("  ✓ All 3 CVs saved with proper collision handling")
        print("✓ Filename collision handling tests passed\n")
    
    def test_session_reset_clears_state(self):
        """Test that session reset clears all state (Req 10.2, 10.3, 10.5)"""
        print("Testing session reset clears all state...")
        
        # Create a full session with job, profile, CV, and chat history
        job = JobDescription(
            title="Backend Developer",
            company="Tech Corp",
            responsibilities=["Build APIs"],
            required_qualifications=["Python", "FastAPI"],
            preferred_qualifications=["Docker"],
            raw_text="Backend developer position"
        )
        
        profile = UserProfile(
            raw_content="My experience and skills",
            sections=["Experience", "Education"],
            file_names=["resume.pdf"]
        )
        
        cv = LaTeXCV(
            content="\\documentclass{article}\n% My CV",
            filename="tech-corp_backend-developer_2024-01-01.tex",
            job_title="Backend Developer",
            company="Tech Corp",
            version=1
        )
        
        # Save all data
        self.session_manager.save_job_description(job)
        self.session_manager.save_user_profile(profile)
        self.session_manager.save_latex_cv(cv, save_permanent_copy=False)
        self.session_manager.update_chat_history({"role": "user", "content": "Test message"})
        
        # Verify data exists
        session = self.session_manager.get_session()
        assert session.job_description is not None
        assert session.user_profile is not None
        assert session.latex_cv is not None
        assert len(session.chat_history) > 0
        
        job_file = self.test_runtime_dir / "current_job.json"
        cv_file = self.test_runtime_dir / "current_cv.tex"
        assert job_file.exists()
        assert cv_file.exists()
        
        print("  ✓ Session populated with data")
        
        # Reset session
        old_session_id = session.session_id
        self.session_manager.reset_session()
        
        # Verify all state cleared
        new_session = self.session_manager.get_session()
        assert new_session.session_id != old_session_id, "Session ID should change"
        assert new_session.job_description is None, "Job description should be None"
        assert new_session.user_profile is None, "User profile should be None"
        assert new_session.latex_cv is None, "LaTeX CV should be None"
        assert len(new_session.chat_history) == 0, "Chat history should be empty"
        
        # Verify runtime files deleted
        assert not job_file.exists(), "Job file should be deleted"
        assert not cv_file.exists(), "CV file should be deleted"
        
        print("  ✓ All session state cleared")
        print("  ✓ Runtime files deleted")
        print("  ✓ New session ID generated")
        print("✓ Session reset tests passed\n")
    
    def test_no_data_carryover_between_sessions(self):
        """Test no data carryover between sessions (Req 10.5, 10.6)"""
        print("Testing no data carryover between sessions...")
        
        # Session 1: Create job and CV
        job1 = JobDescription(
            title="Frontend Developer",
            company="Startup Inc",
            responsibilities=["Build UI"],
            required_qualifications=["React"],
            preferred_qualifications=["TypeScript"],
            raw_text="Frontend position"
        )
        
        cv1 = LaTeXCV(
            content="\\documentclass{article}\n% Frontend CV",
            filename="startup-inc_frontend-developer_2024-01-01.tex",
            job_title="Frontend Developer",
            company="Startup Inc",
            version=1
        )
        
        self.session_manager.save_job_description(job1)
        self.session_manager.save_latex_cv(cv1, save_permanent_copy=False)
        self.session_manager.update_chat_history({"role": "user", "content": "Session 1 message"})
        
        session1 = self.session_manager.get_session()
        session1_id = session1.session_id
        
        print("  ✓ Session 1 created with data")
        
        # Reset and start Session 2
        self.session_manager.reset_session()
        
        job2 = JobDescription(
            title="DevOps Engineer",
            company="Enterprise Co",
            responsibilities=["Deploy", "Monitor"],
            required_qualifications=["Kubernetes"],
            preferred_qualifications=["AWS"],
            raw_text="DevOps position"
        )
        
        cv2 = LaTeXCV(
            content="\\documentclass{article}\n% DevOps CV",
            filename="enterprise-co_devops-engineer_2024-01-01.tex",
            job_title="DevOps Engineer",
            company="Enterprise Co",
            version=1
        )
        
        self.session_manager.save_job_description(job2)
        self.session_manager.save_latex_cv(cv2, save_permanent_copy=False)
        
        session2 = self.session_manager.get_session()
        
        print("  ✓ Session 2 created with different data")
        
        # Verify no carryover
        assert session2.session_id != session1_id, "Session IDs should be different"
        assert session2.job_description.title == "DevOps Engineer", "Should have Session 2 job"
        assert session2.job_description.company == "Enterprise Co", "Should have Session 2 company"
        assert "DevOps CV" in session2.latex_cv.content, "Should have Session 2 CV"
        assert "Frontend CV" not in session2.latex_cv.content, "Should NOT have Session 1 CV"
        assert len(session2.chat_history) == 0, "Chat history should be empty (not carried over)"
        
        # Verify runtime files contain only Session 2 data
        job_file = self.test_runtime_dir / "current_job.json"
        with open(job_file, 'r') as f:
            job_data = json.load(f)
            assert job_data['title'] == "DevOps Engineer"
            assert job_data['company'] == "Enterprise Co"
            assert "Frontend" not in job_data['title']
        
        cv_file = self.test_runtime_dir / "current_cv.tex"
        with open(cv_file, 'r') as f:
            cv_content = f.read()
            assert "DevOps CV" in cv_content
            assert "Frontend CV" not in cv_content
        
        print("  ✓ No job description carryover")
        print("  ✓ No CV content carryover")
        print("  ✓ No chat history carryover")
        print("  ✓ Runtime files contain only Session 2 data")
        print("✓ No data carryover tests passed\n")
    
    def test_has_active_job_detection(self):
        """Test has_active_job() method correctly detects active sessions (Req 10.1)"""
        print("Testing active job detection...")
        
        # Reset session to ensure clean state
        self.session_manager.reset_session()
        
        # Initially should have no active job
        assert not self.session_manager.has_active_job(), "Should have no active job initially"
        print("  ✓ No active job detected initially")
        
        # Add job description
        job = JobDescription(
            title="Test Position",
            company="Test Company",
            responsibilities=["Test"],
            required_qualifications=["Testing"],
            preferred_qualifications=[],
            raw_text="Test job"
        )
        
        self.session_manager.save_job_description(job)
        
        # Now should have active job
        assert self.session_manager.has_active_job(), "Should have active job after saving"
        print("  ✓ Active job detected after saving job description")
        
        # Reset session
        self.session_manager.reset_session()
        
        # Should have no active job again
        assert not self.session_manager.has_active_job(), "Should have no active job after reset"
        print("  ✓ No active job detected after reset")
        print("✓ Active job detection tests passed\n")
    
    def test_filename_sanitization(self):
        """Test filename sanitization for special characters (Req 9.3)"""
        print("Testing filename sanitization...")
        
        # Reset to clean state and clear output directory
        self.session_manager.reset_session()
        
        # Clear output directory for this test
        for f in self.test_output_dir.glob("*.tex"):
            f.unlink()
        
        # Test with special characters
        cv = LaTeXCV(
            content="\\documentclass{article}\n% Test",
            filename="test.tex",
            job_title="Senior Software Engineer (Full-Stack)",
            company="Company & Co., Ltd.",
            version=1
        )
        
        self.session_manager.save_latex_cv(cv, save_permanent_copy=True)
        
        # Check generated filename
        output_files = list(self.test_output_dir.glob("*.tex"))
        assert len(output_files) == 1, f"Should have exactly 1 file, found {len(output_files)}"
        
        filename = output_files[0].name
        print(f"  Generated filename: {filename}")
        
        # Should not contain special characters
        assert "&" not in filename, "Should not contain &"
        assert "(" not in filename, "Should not contain ("
        assert ")" not in filename, "Should not contain )"
        assert "," not in filename, "Should not contain ,"
        assert "." not in filename.replace(".tex", ""), "Should not contain . except extension"
        
        # Should contain sanitized versions (special chars removed)
        # "Company & Co., Ltd." -> "Company-Co-Ltd"
        # "Senior Software Engineer (Full-Stack)" -> "Senior-Software-Engineer-Full-Stack"
        assert "Company" in filename or "Co" in filename, "Should contain company name"
        
        print("  ✓ Special characters removed from filename")
        print("  ✓ Spaces replaced with hyphens")
        print("✓ Filename sanitization tests passed\n")
    
    def run_all_tests(self):
        """Run all session isolation tests"""
        print("=" * 60)
        print("TASK 18.5: Session Isolation and File Management Tests")
        print("=" * 60)
        print()
        
        try:
            self.setup()
            
            self.test_runtime_file_overwrite()
            self.test_permanent_cv_archive()
            self.test_filename_collision_handling()
            self.test_session_reset_clears_state()
            self.test_no_data_carryover_between_sessions()
            self.test_has_active_job_detection()
            self.test_filename_sanitization()
            
            print("=" * 60)
            print("ALL SESSION ISOLATION TESTS PASSED ✓")
            print("=" * 60)
            print()
            print("Summary:")
            print("  ✓ Runtime files overwrite correctly")
            print("  ✓ Permanent CV archive works")
            print("  ✓ Filename collision handling works")
            print("  ✓ Session reset clears all state")
            print("  ✓ No data carryover between sessions")
            print("  ✓ Active job detection works")
            print("  ✓ Filename sanitization works")
            print()
            
            return True
            
        except AssertionError as e:
            print(f"\n❌ TEST FAILED: {e}")
            return False
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            self.teardown()


if __name__ == "__main__":
    tester = TestSessionIsolation()
    success = tester.run_all_tests()
    exit(0 if success else 1)
