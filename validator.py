def validate_output(corep_output: dict) -> list[str]:
    warnings = []
    
    # Check required top-level keys
    if "template" not in corep_output:
        warnings.append("Missing 'template' field in COREP output")
    
    if "fields" not in corep_output:
        warnings.append("Missing 'fields' array in COREP output")
        return warnings
    
    fields = corep_output["fields"]
    if not isinstance(fields, list):
        warnings.append("'fields' must be an array")
        return warnings
    
    if len(fields) == 0:
        warnings.append("No fields populated in COREP output")
        return warnings
    
    # Extract numeric values for validation
    values = {}
    for idx, field in enumerate(fields):
        if not isinstance(field, dict):
            warnings.append(f"Field at index {idx} is not an object")
            continue
        
        # Check required field keys
        for key in ["row", "name", "value", "rule_reference"]:
            if key not in field:
                warnings.append(f"Field {idx} missing required key '{key}'")
        
        # Validate numeric values
        row = field.get("row", "")
        value_str = field.get("value", "")
        try:
            if value_str.replace(".", "", 1).isdigit():
                values[row] = float(value_str)
        except:
            pass
    
    # C_01.00 business rule validations
    if "010" in values and values["010"] <= 0:
        warnings.append("CET1 capital (row 010) must be positive")
    
    if "040" in values:
        # Calculate expected total from components
        total_components = sum(values.get(row, 0) for row in ["010", "020", "030"])
        if total_components > 0 and abs(values["040"] - total_components) > 0.01 * total_components:
            warnings.append(
                f"Total capital (row 040={values['040']:,.0f}) does not match sum of components ({total_components:,.0f})"
            )
    
    return warnings