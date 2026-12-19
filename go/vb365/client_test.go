package vb365_test

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"net/http/httptest"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"testing"

	"github.com/Cenvora/veeam-365/go/vb365"
)

type mock struct {
	*httptest.Server
	logouts atomic.Int32
}

func newMock(t *testing.T) *mock {
	m := &mock{}
	jobs := make([]map[string]string, 5)
	for i := range jobs {
		jobs[i] = map[string]string{"id": fmt.Sprintf("j%d", i), "name": fmt.Sprintf("job %d", i)}
	}
	send := func(w http.ResponseWriter, status int, v any) {
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(status)
		_ = json.NewEncoder(w).Encode(v)
	}
	mux := http.NewServeMux()
	mux.HandleFunc("POST /{v}/token", func(w http.ResponseWriter, r *http.Request) {
		send(w, 200, map[string]any{"access_token": "t1", "refresh_token": "r1", "expires_in": 3600})
	})
	mux.HandleFunc("POST /{v}/token/logout", func(w http.ResponseWriter, r *http.Request) {
		m.logouts.Add(1)
		w.WriteHeader(204)
	})
	mux.HandleFunc("GET /{v}/Jobs", func(w http.ResponseWriter, r *http.Request) {
		offset, _ := strconv.Atoi(r.URL.Query().Get("offset"))
		end := min(offset+2, len(jobs)) // server caps pages at 2
		send(w, 200, map[string]any{"offset": offset, "limit": 2, "results": jobs[offset:end]})
	})
	for _, v := range []string{"v6", "v7"} {
		mux.HandleFunc("GET /"+v+"/ServiceInstance", func(w http.ResponseWriter, r *http.Request) {
			send(w, 401, map[string]string{"message": "unauthorized"})
		})
	}
	mux.HandleFunc("GET /{v}/Jobs/{id}", func(w http.ResponseWriter, r *http.Request) {
		if r.PathValue("id") == "revoked" {
			send(w, 401, map[string]string{"errorCode": "Unauthorized", "message": "session revoked"})
			return
		}
		if r.Header.Get("Authorization") != "Bearer t1" {
			send(w, 400, map[string]string{"errorCode": "BadRequest", "message": "missing headers"})
			return
		}
		for _, j := range jobs {
			if j["id"] == r.PathValue("id") {
				send(w, 200, j)
				return
			}
		}
		send(w, 404, map[string]string{"errorCode": "ItemNotFound", "message": "job " + r.PathValue("id") + " not found"})
	})
	mux.HandleFunc("POST /v8/Jobs", func(w http.ResponseWriter, r *http.Request) {
		var body map[string]any
		_ = json.NewDecoder(r.Body).Decode(&body)
		body["id"] = "new"
		send(w, 201, body)
	})
	m.Server = httptest.NewServer(mux)
	t.Cleanup(m.Close)
	return m
}

func connect(t *testing.T, m *mock, version string) *vb365.Client {
	t.Helper()
	c, err := vb365.Connect(context.Background(), vb365.Config{BaseURL: m.URL, Username: "svc", Password: "pw", APIVersion: version})
	if err != nil {
		t.Fatalf("connect: %v", err)
	}
	return c
}

func TestVersion(t *testing.T) {
	core, versions, err := vb365.Version()
	if err != nil {
		t.Fatal(err)
	}
	if core == "" || versions[len(versions)-1] != vb365.KnownVersions[len(vb365.KnownVersions)-1] {
		t.Fatalf("core %q versions %v", core, versions)
	}
}

func TestCallInto(t *testing.T) {
	m := newMock(t)
	c := connect(t, m, "v8")
	if c.APIVersion() != "v8" {
		t.Fatalf("api version %q", c.APIVersion())
	}
	var job struct{ ID, Name string }
	if err := c.CallInto(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": "j3"}, nil, &job); err != nil {
		t.Fatal(err)
	}
	if job.ID != "j3" || job.Name != "job 3" {
		t.Fatalf("job %+v", job)
	}
}

func TestCallAllFollowsPages(t *testing.T) {
	c := connect(t, newMock(t), "v8")
	items, err := c.CallAll(context.Background(), vb365.OpJob_Get, nil)
	if err != nil {
		t.Fatal(err)
	}
	if len(items) != 5 || !strings.Contains(string(items[4]), `"j4"`) {
		t.Fatalf("items %s", items)
	}
}

func TestBody(t *testing.T) {
	c := connect(t, newMock(t), "v8")
	raw, err := c.Call(context.Background(), vb365.OpJob_Add, nil, map[string]string{"name": "nightly"})
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(raw), `"id":"new"`) {
		t.Fatalf("got %s", raw)
	}
}

func TestErrors(t *testing.T) {
	c := connect(t, newMock(t), "v7")
	ctx := context.Background()
	var e *vb365.Error

	_, err := c.Call(ctx, vb365.OpJob_GetById, vb365.Params{"jobId": "nope"}, nil)
	if !errors.As(err, &e) || e.Kind != "api" || e.Status != 404 || e.Code != "ItemNotFound" {
		t.Fatalf("api error: %#v", err)
	}
	_, err = c.Call(ctx, vb365.OpJob_Get, vb365.Params{"organizationId": "o"}, nil)
	if !errors.As(err, &e) || e.Kind != "not_in_version" {
		t.Fatalf("not in version: %#v", err)
	}
	_, err = c.Call(ctx, vb365.OpJob_GetById, nil, nil)
	if !errors.As(err, &e) || e.Kind != "argument" {
		t.Fatalf("missing arg: %#v", err)
	}
}

func TestConcurrentAndLogout(t *testing.T) {
	m := newMock(t)
	c := connect(t, m, "v8")
	var wg sync.WaitGroup
	for i := range 50 {
		wg.Go(func() {
			if _, err := c.Call(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": fmt.Sprintf("j%d", i%5)}, nil); err != nil {
				t.Error(err)
			}
		})
	}
	wg.Wait()
	if err := c.Logout(context.Background()); err != nil {
		t.Fatal(err)
	}
	if m.logouts.Load() != 1 {
		t.Fatal("logout not sent")
	}
	var e *vb365.Error
	if _, err := c.Call(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": "j0"}, nil); !errors.As(err, &e) || e.Kind != "argument" {
		t.Fatalf("call after logout: %v", err)
	}
}

func TestSupports(t *testing.T) {
	for _, c := range []struct {
		version, op, param string
		want               bool
	}{
		{"v8", "Job_Get", "limit", true},
		{"v7", "job_get", "limit", false},
		{"v9", "job_remove_selected_items", "body", true},
		{"v9", "copy_job_start", "body", false},
	} {
		got, err := vb365.Supports(c.version, c.op, c.param)
		if err != nil || got != c.want {
			t.Errorf("Supports(%q, %q, %q) = %v, %v; want %v", c.version, c.op, c.param, got, err, c.want)
		}
	}
}

func TestRedirectsRefusedByDefault(t *testing.T) {
	var hits atomic.Int32
	target := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		hits.Add(1)
		_, _ = w.Write([]byte(`{"id":"j0"}`))
	}))
	defer target.Close()
	front := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method == http.MethodPost {
			w.Header().Set("Content-Type", "application/json")
			_, _ = w.Write([]byte(`{"access_token":"t1","refresh_token":"r1","expires_in":3600}`))
			return
		}
		http.Redirect(w, r, target.URL+"/internal", http.StatusFound)
	}))
	defer front.Close()
	c, err := vb365.Connect(context.Background(), vb365.Config{BaseURL: front.URL, Username: "svc", Password: "pw", APIVersion: "v8"})
	if err != nil {
		t.Fatalf("connect: %v", err)
	}
	_, err = c.Call(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": "j0"}, nil)
	var e *vb365.Error
	if !errors.As(err, &e) || e.Status != http.StatusFound {
		t.Fatalf("want the 302 reported as an error, got %#v", err)
	}
	if hits.Load() != 0 {
		t.Fatalf("redirect target was requested %d times", hits.Load())
	}
}

func TestMaxResponseBytes(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		if r.Method == http.MethodPost {
			_, _ = w.Write([]byte(`{"access_token":"t1","refresh_token":"r1","expires_in":3600}`))
			return
		}
		_, _ = w.Write([]byte(`{"id":"j0","pad":"` + strings.Repeat("x", 4096) + `"}`))
	}))
	defer srv.Close()
	call := func(max int64) error {
		c, err := vb365.Connect(context.Background(), vb365.Config{BaseURL: srv.URL, Username: "svc", Password: "pw", APIVersion: "v8", MaxResponseBytes: max})
		if err != nil {
			t.Fatal(err)
		}
		_, err = c.Call(context.Background(), vb365.OpJob_GetById, vb365.Params{"jobId": "j0"}, nil)
		return err
	}
	var e *vb365.Error
	if err := call(1024); !errors.As(err, &e) || !strings.Contains(e.Message, "limit") {
		t.Fatalf("over the cap: %#v", err)
	}
	if err := call(0); err != nil {
		t.Fatalf("default cap should allow 4 KiB: %v", err)
	}
	if err := call(-1); err != nil {
		t.Fatalf("negative means unlimited: %v", err)
	}
}
