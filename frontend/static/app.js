$(document).ready(function() {
    // Initialize Select2 for symptoms dropdown
    $('#symptoms').select2({
        placeholder: "Search and select symptoms...",
        allowClear: true,
        width: 'resolve'
    });

    // Form submission handler
    $('#recommenderForm').on('submit', function(e) {
        e.preventDefault();

        const symptoms = $('#symptoms').val();
        
        if (!symptoms || symptoms.length === 0) {
            alert('Please select at least one symptom.');
            return;
        }

        // Prepare payload
        const payload = {
            age: $('#age').val(),
            gender: $('#gender').val(),
            symptoms: symptoms,
            free_text: $('#free_text').val()
        };

        // UI states
        $('#emptyState').addClass('hidden');
        $('#resultsState').addClass('hidden');
        $('#loadingState').removeClass('hidden');
        $('#submitBtn').prop('disabled', true).html('<i class="fa-solid fa-spinner fa-spin"></i> Analyzing...');

        // API Call
        $.ajax({
            url: '/recommend',
            type: 'POST',
            contentType: 'application/json',
            data: JSON.stringify(payload),
            success: function(response) {
                renderResults(response);
            },
            error: function(xhr) {
                alert('Error generating recommendations. Please try again.');
                console.error(xhr);
                
                // Reset UI
                $('#loadingState').addClass('hidden');
                $('#emptyState').removeClass('hidden');
                $('#submitBtn').prop('disabled', false).html('<i class="fa-solid fa-wand-magic-sparkles"></i> Generate Recommendations');
            }
        });
    });

    function renderResults(data) {
        // Hide loading, show results
        $('#loadingState').addClass('hidden');
        $('#resultsState').removeClass('hidden');
        $('#submitBtn').prop('disabled', false).html('<i class="fa-solid fa-wand-magic-sparkles"></i> Update Recommendations');

        // Populate Summary
        const scorePct = data.top_condition ? Math.round(data.top_condition.score * 100) : 0;
        $('#resScore').text(scorePct > 0 ? `${scorePct}% Match` : 'N/A');
        $('#resCondition').text(data.top_condition ? data.top_condition.name : 'Unknown');
        $('#resExplanation').text(data.explanation || 'Insufficient data to explain.');

        // Populate Tests
        const $testsList = $('#resTests');
        $testsList.empty();
        if (data.tests && data.tests.length > 0) {
            data.tests.forEach(test => {
                $testsList.append(`<li>${test}</li>`);
            });
        } else {
            $testsList.append('<li><i>No specific internal tests recommended; clinical checking required.</i></li>');
        }

        // Populate Specialists
        const $specList = $('#resSpecialists');
        $specList.empty();
        if (data.specialists && data.specialists.length > 0) {
            data.specialists.forEach(spec => {
                $specList.append(`<li>${spec}</li>`);
            });
        } else {
            $specList.append('<li>General Physician</li>');
        }

        // Populate Next Step
        $('#resNextStep').text(data.next_step || 'Consult a medical professional.');
        
        // Alert styling based on severity
        const severity = data.top_condition ? data.top_condition.severity : 'low';
        const $alertCard = $('.next-step-card');
        
        $alertCard.removeClass('alert-danger alert-warning alert-info');
        if (severity === 'high') {
            $alertCard.css({'border-left-color': 'var(--danger)', 'background': '#fef2f2'});
            $alertCard.find('h3').css('color', '#991b1b');
        } else if (severity === 'medium') {
            $alertCard.css({'border-left-color': 'var(--warning)', 'background': '#fffbeb'});
            $alertCard.find('h3').css('color', '#b45309');
        } else {
            $alertCard.css({'border-left-color': 'var(--success)', 'background': '#f0fdf4'});
            $alertCard.find('h3').css('color', '#166534');
        }
    }
});
