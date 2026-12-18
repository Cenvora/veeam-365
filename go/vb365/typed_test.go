package vb365_test

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/Cenvora/veeam-365/go/vb365"
	"github.com/Cenvora/veeam-365/go/vb365/models"
)

func ptr[T any](v T) *T { return &v }

func TestTypedGet(t *testing.T) {
	c := connect(t, newMock(t), "v8")
	job, err := c.Job_GetById(context.Background(), "j3")
	if err != nil {
		t.Fatal(err)
	}
	if job.ID == nil || *job.ID != "j3" || job.Name == nil || *job.Name != "job 3" || job.BackupType != nil {
		t.Fatalf("job %+v", job)
	}
	var apiErr *vb365.Error
	if _, err := c.Job_GetById(context.Background(), "nope"); !errors.As(err, &apiErr) || apiErr.Status != 404 {
		t.Fatalf("want a 404 *vb365.Error, got %v", err)
	}
}

func TestTypedAllAndPage(t *testing.T) {
	c := connect(t, newMock(t), "v8")
	jobs, err := c.Job_GetAll(context.Background(), &vb365.Job_GetParams{Offset: ptr(int64(3))})
	if err != nil {
		t.Fatal(err)
	}
	if len(jobs) != 2 || *jobs[0].ID != "j3" || *jobs[1].ID != "j4" {
		t.Fatalf("jobs %+v", jobs)
	}
	page, err := c.Job_Get(context.Background(), &vb365.Job_GetParams{Offset: ptr(int64(2))})
	if err != nil {
		t.Fatal(err)
	}
	if len(page.Results) != 2 || *page.Results[0].ID != "j2" || page.Limit == nil || *page.Limit != 2 {
		t.Fatalf("page %+v", page)
	}
}

func TestTypedBody(t *testing.T) {
	c := connect(t, newMock(t), "v8")
	job, err := c.Job_Add(context.Background(), &models.RESTCreateBackupJob{Name: ptr("nightly"), BackupType: ptr(models.RESTCreateBackupJobBackupTypeSelectedItems)}, nil)
	if err != nil {
		t.Fatal(err)
	}
	if *job.ID != "new" || *job.Name != "nightly" || *job.BackupType != models.RESTJobBackupTypeSelectedItems {
		t.Fatalf("job %+v", job)
	}
}

// A server that strays from the spec: a number where a string belongs, an enum
// value the spec does not list, a timestamp without a zone and one that is not a
// timestamp at all. Everything else must still decode.
func TestTypedToleratesSpecDrift(t *testing.T) {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /v8/token", func(w http.ResponseWriter, r *http.Request) {
		_ = json.NewEncoder(w).Encode(map[string]any{"access_token": "t1", "refresh_token": "r1", "expires_in": 3600})
	})
	mux.HandleFunc("GET /v8/Jobs/{id}", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"id":"j1","name":42,"backupType":"FutureJobType","description":"d","extra":{"a":1}}`))
	})
	mux.HandleFunc("GET /v8/JobSessions/{id}", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"id":"s1","creationTime":"2026-01-02T03:04:05.123","endTime":"soon"}`))
	})
	srv := httptest.NewServer(mux)
	t.Cleanup(srv.Close)

	var mismatches []string
	c, err := vb365.Connect(context.Background(), vb365.Config{
		BaseURL: srv.URL, Username: "svc", Password: "pw", APIVersion: "v8",
		OnSpecMismatch: func(op string, err error) { mismatches = append(mismatches, op+": "+err.Error()) },
	})
	if err != nil {
		t.Fatal(err)
	}
	job, err := c.Job_GetById(context.Background(), "j1")
	if err != nil {
		t.Fatal(err)
	}
	if *job.ID != "j1" || (job.Name != nil && *job.Name != "") || *job.BackupType != "FutureJobType" || *job.Description != "d" {
		t.Fatalf("job %+v", job)
	}
	if len(mismatches) != 1 {
		t.Fatalf("mismatches %v", mismatches)
	}

	s, err := c.JobSession_GetById(context.Background(), "s1")
	if err != nil {
		t.Fatal(err)
	}
	want := time.Date(2026, 1, 2, 3, 4, 5, 123e6, time.UTC)
	if !s.CreationTime.Equal(want) || !s.EndTime.IsZero() || s.EndTime.Raw != "soon" {
		t.Fatalf("times %v %+v", s.CreationTime, s.EndTime)
	}
	out, _ := json.Marshal(s.EndTime)
	if string(out) != `"soon"` {
		t.Fatalf("round trip %s", out)
	}
	if len(mismatches) != 1 {
		t.Fatalf("time parsing must not report mismatches: %v", mismatches)
	}
}
