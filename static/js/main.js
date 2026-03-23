document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('uploadForm');
    const imagesInput = document.getElementById('images');
    const preview = document.getElementById('preview');
    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.getElementById('btnText');
    const btnSpinner = document.getElementById('btnSpinner');
    const progress = document.getElementById('progress');
    const errorDiv = document.getElementById('error');
    const errorMsg = document.getElementById('errorMsg');

    // 图片预览
    imagesInput.addEventListener('change', function(e) {
        preview.innerHTML = '';
        const files = Array.from(e.target.files);

        if (files.length > 10) {
            showError('最多只能上传 10 张图片');
            imagesInput.value = '';
            return;
        }

        files.forEach(file => {
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    preview.appendChild(img);
                };
                reader.readAsDataURL(file);
            }
        });
    });

    // 表单提交
    form.addEventListener('submit', function(e) {
        e.preventDefault();

        const formData = new FormData(form);
        const files = imagesInput.files;

        if (files.length === 0) {
            showError('请至少上传一张图片');
            return;
        }

        // 显示加载状态
        submitBtn.disabled = true;
        btnText.textContent = '生成中...';
        btnSpinner.classList.remove('d-none');
        progress.classList.remove('d-none');
        errorDiv.classList.add('d-none');

        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                window.location.href = data.redirect;
            } else {
                showError(data.error);
                resetButton();
            }
        })
        .catch(error => {
            showError('网络错误：' + error.message);
            resetButton();
        });
    });

    function showError(message) {
        errorMsg.textContent = message;
        errorDiv.classList.remove('d-none');
        progress.classList.add('d-none');
    }

    function resetButton() {
        submitBtn.disabled = false;
        btnText.textContent = '生成日记';
        btnSpinner.classList.add('d-none');
    }
});
