// Oracle driver: runs the unmodified Tania growth domain (Crop) on JSON-line sequences.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"

	"github.com/Tanibox/tania-core/src/growth/domain"
	"github.com/Tanibox/tania-core/src/growth/query"
	uuid "github.com/satori/go.uuid"
)

type bag struct{}

func (bag) Code() string { return "BAG" }

type service struct {
	areas map[uuid.UUID]query.CropAreaQueryResult
}

func (s service) FindAreaByID(uid uuid.UUID) domain.ServiceResult {
	if a, ok := s.areas[uid]; ok {
		return domain.ServiceResult{Result: a}
	}
	return domain.ServiceResult{Result: query.CropAreaQueryResult{}}
}
func (s service) FindMaterialByID(uid uuid.UUID) domain.ServiceResult {
	return domain.ServiceResult{Result: query.CropMaterialQueryResult{UID: uid, Name: "Tomato Super One"}}
}
func (s service) FindByBatchID(string) domain.ServiceResult { return domain.ServiceResult{} }

var errNames = map[int]string{
	domain.CropErrorInvalidCropType:                    "CREATE_INVALID_CROP_TYPE",
	domain.CropContainerErrorInvalidType:               "CREATE_INVALID_CONTAINER",
	domain.CropContainerErrorInvalidQuantity:           "CREATE_INVALID_QUANTITY",
	domain.CropContainerErrorInvalidTrayCell:           "CREATE_INVALID_TRAY_CELL",
	domain.CropMoveToAreaErrorSourceAreaNotFound:       "MOVE_SOURCE_NOT_FOUND",
	domain.CropMoveToAreaErrorDestinationAreaNotFound:  "MOVE_DESTINATION_NOT_FOUND",
	domain.CropMoveToAreaErrorInvalidQuantity:          "MOVE_INVALID_QUANTITY",
	domain.CropMoveToAreaErrorInvalidAreaRules:         "MOVE_INVALID_AREA_RULES",
	domain.CropMoveToAreaErrorCannotBeSame:             "MOVE_SAME_AREA",
	domain.CropMoveToAreaErrorInvalidExistingArea:      "MOVE_INVALID_EXISTING_AREA",
	domain.CropHarvestErrorInvalidSourceArea:           "HARVEST_INVALID_SOURCE",
	domain.CropHarvestErrorSourceAreaNotFound:          "HARVEST_SOURCE_NOT_FOUND",
	domain.CropHarvestErrorNotEnoughQuantity:           "HARVEST_NOT_ENOUGH_QUANTITY",
	domain.CropHarvestErrorInvalidHarvestType:          "HARVEST_INVALID_TYPE",
	domain.CropDumpErrorSourceAreaNotFound:             "DUMP_SOURCE_NOT_FOUND",
	domain.CropDumpErrorInvalidQuantity:                "DUMP_INVALID_QUANTITY",
	domain.CropDumpErrorNotEnoughQuantity:              "DUMP_NOT_ENOUGH_QUANTITY",
}

type op struct {
	Op       string  `json:"op"`
	From     string  `json:"from"`
	To       string  `json:"to"`
	Area     string  `json:"area"`
	Qty      int     `json:"qty"`
	Type     string  `json:"type"`
	Produced float32 `json:"produced"`
	Unit     string  `json:"unit"`
}

type input struct {
	Areas  map[string]string `json:"areas"`
	Create struct {
		Area      string `json:"area"`
		Type      string `json:"type"`
		Qty       int    `json:"qty"`
		Container string `json:"container"`
		Cell      int    `json:"cell"`
	} `json:"create"`
	Ops []op `json:"ops"`
}

func main() {
	ns := uuid.NewV5(uuid.UUID{}, "tania")
	reader := bufio.NewReaderSize(os.Stdin, 1<<20)
	for {
		line, err := reader.ReadBytes('\n')
		if len(line) == 0 && err != nil {
			break
		}
		var in input
		if e := json.Unmarshal(line, &in); e != nil {
			panic(e)
		}
		ids := map[string]uuid.UUID{}
		names := map[uuid.UUID]string{}
		svc := service{areas: map[uuid.UUID]query.CropAreaQueryResult{}}
		for name, typ := range in.Areas {
			id := uuid.NewV5(ns, name)
			ids[name] = id
			names[id] = name
			svc.areas[id] = query.CropAreaQueryResult{UID: id, Type: typ}
		}
		idOf := func(name string) uuid.UUID {
			if id, ok := ids[name]; ok {
				return id
			}
			return uuid.NewV5(ns, "missing/"+name)
		}
		name := func(id uuid.UUID) string { return names[id] }

		var container domain.CropContainerType
		switch in.Create.Container {
		case "TRAY":
			container = domain.Tray{Cell: in.Create.Cell}
		case "POT":
			container = domain.Pot{}
		default:
			container = bag{}
		}
		out := map[string]interface{}{}
		crop, cerr := domain.CreateCropBatch(svc, idOf(in.Create.Area), in.Create.Type, uuid.NewV5(ns, "seed"), in.Create.Qty, container)
		if cerr != nil {
			out["create"] = errNames[cerr.(domain.CropError).Code]
			emit(out)
			continue
		}
		out["create"] = nil
		state := func() map[string]interface{} {
			s := map[string]interface{}{"status": crop.Status.Code}
			s["initial"] = map[string]interface{}{"area": name(crop.InitialArea.AreaUID), "initial": crop.InitialArea.InitialQuantity, "current": crop.InitialArea.CurrentQuantity}
			moved := []interface{}{}
			for _, m := range crop.MovedArea {
				moved = append(moved, map[string]interface{}{"area": name(m.AreaUID), "source": name(m.SourceAreaUID), "initial": m.InitialQuantity, "current": m.CurrentQuantity})
			}
			s["moved"] = moved
			harvest := []interface{}{}
			for _, h := range crop.HarvestedStorage {
				harvest = append(harvest, map[string]interface{}{"source": name(h.SourceAreaUID), "qty": h.Quantity, "grams": float64(h.ProducedGramQuantity)})
			}
			s["harvest"] = harvest
			trash := []interface{}{}
			for _, t := range crop.Trash {
				trash = append(trash, map[string]interface{}{"source": name(t.SourceAreaUID), "qty": t.Quantity})
			}
			s["trash"] = trash
			return s
		}
		out["start"] = state()
		steps := []interface{}{}
		for _, o := range in.Ops {
			var oerr error
			switch o.Op {
			case "move":
				oerr = crop.MoveToArea(svc, idOf(o.From), idOf(o.To), o.Qty)
			case "harvest":
				oerr = crop.Harvest(svc, idOf(o.Area), o.Type, o.Produced, domain.GetProducedUnit(o.Unit), "")
			case "dump":
				oerr = crop.Dump(svc, idOf(o.Area), o.Qty, "")
			}
			step := map[string]interface{}{"state": state()}
			if oerr != nil {
				step["error"] = errNames[oerr.(domain.CropError).Code]
			} else {
				step["error"] = nil
			}
			steps = append(steps, step)
		}
		out["steps"] = steps
		emit(out)
		if err != nil {
			break
		}
	}
}

func emit(v interface{}) {
	b, _ := json.Marshal(v)
	fmt.Println(string(b))
}
