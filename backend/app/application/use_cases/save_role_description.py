from app.domain.entities.role import DescriptionStatus
from app.domain.entities.role_description import RoleDescription
from app.domain.interfaces.role_description_repository import RoleDescriptionRepository
from app.domain.interfaces.role_repository import RoleRepository
from app.domain.exceptions.application_errors import InvalidStateError, ResourceNotFoundError


class SaveRoleDescriptionUseCase:
    def __init__(self, descriptions: RoleDescriptionRepository, roles: RoleRepository) -> None:
        self._descriptions = descriptions
        self._roles = roles

    def execute(self, role_id: int, tenant_id: int, data: dict[str, object]) -> RoleDescription:
        role = self._roles.get_scoped(role_id, tenant_id)
        if role is None:
            raise ResourceNotFoundError("role not found")
        if role.description_status in (DescriptionStatus.SUBMITTED, DescriptionStatus.VALIDATED):
            raise InvalidStateError("submitted role definitions cannot be changed")
        current = self._descriptions.current_scoped(role_id, tenant_id)
        version = 1 if current is None else current.version + 1 if current.is_validated else current.version
        identifier = None if current is None or current.is_validated else current.role_description_id
        accepted_ai_suggestion = bool(data.get("accepted_ai_suggestion", False))
        people_count_raw = data.get("people_count")
        people_count = (
            people_count_raw
            if isinstance(people_count_raw, int) and not isinstance(people_count_raw, bool)
            else None
        )
        equipment_raw = data.get("equipment_process_refs")
        equipment_process_refs = str(equipment_raw) if equipment_raw is not None else None
        description = RoleDescription(
            identifier,
            role_id,
            version,
            people_count,
            role_definition=str(data.get("role_definition", "")),
            key_responsibilities=str(data.get("key_responsibilities", "")),
            kpis=str(data.get("kpis", "")),
            education_certifications=str(data.get("education_certifications", "")),
            minimum_relevant_experience=str(data.get("minimum_relevant_experience", "")),
            knowledge_required=str(data.get("knowledge_required", "")),
            skills_required=str(data.get("skills_required", "")),
            attitudes_behaviours=str(data.get("attitudes_behaviours", "")),
            equipment_process_refs=equipment_process_refs,
            ai_refined=accepted_ai_suggestion,
            validated_by_employee_id=None,
            validated_at=None,
        )
        saved = self._descriptions.save(description)
        self._roles.set_description_status(role_id, tenant_id, DescriptionStatus.DRAFT.value)
        return saved
