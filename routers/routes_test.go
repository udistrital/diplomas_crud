package routers_test

import (
	"net/http"
	"net/http/httptest"
	"testing"

	beego "github.com/beego/beego/v2/server/web"
	_ "github.com/udistrital/diplomas_crud/routers"
)

func TestWorkflowRoutesKeepIdentifierLast(t *testing.T) {
	for _, tc := range []struct{ method, path string }{
		{"POST", "/v1/documento_digital/estado/invalid"},
		{"PUT", "/v1/documento_digital/uuid/invalid"},
		{"POST", "/v1/documento_digital/firma/revertir/invalid"},
		{"POST", "/v1/documento_digital/firma/invalid"},
		{"POST", "/v1/documento_digital/diploma/invalid"},
		{"POST", "/v1/diploma_digital/registro/invalid"},
	} {
		t.Run(tc.path, func(t *testing.T) {
			result := httptest.NewRecorder()
			beego.BeeApp.Handlers.ServeHTTP(result, httptest.NewRequest(tc.method, tc.path, nil))
			if result.Code != http.StatusBadRequest {
				t.Fatalf("ruta no alcanzó validación de id: HTTP %d %s", result.Code, result.Body.String())
			}
		})
	}
}
